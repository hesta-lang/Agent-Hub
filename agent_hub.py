from __future__ import annotations

import argparse
import datetime as dt
import os
import pathlib
import subprocess
import sys
import textwrap
import uuid

from dotenv import load_dotenv
from anthropic import Anthropic
from openai import OpenAI

IGNORED_DIRS = {".git", ".venv", "venv", "node_modules", "build", "dist", "__pycache__", ".gradle"}
TEXT_SUFFIXES = {".py", ".c", ".cc", ".cpp", ".h", ".hpp", ".java", ".kt", ".js", ".ts", ".tsx", ".jsx", ".md", ".txt", ".json", ".yml", ".yaml", ".toml", ".ini", ".cmake", ".gradle", ".xml", ".sh"}


def run_git(repo: pathlib.Path, *args: str, check: bool = True) -> str:
    p = subprocess.run(["git", *args], cwd=repo, text=True, capture_output=True)
    if check and p.returncode:
        raise RuntimeError(p.stderr.strip() or f"git {' '.join(args)} failed")
    return p.stdout


def collect_context(repo: pathlib.Path, max_files: int, max_chars: int) -> str:
    files = run_git(repo, "ls-files", "-co", "--exclude-standard").splitlines()
    chunks: list[str] = []
    total = 0
    used = 0
    for rel in files:
        path = pathlib.PurePosixPath(rel)
        if any(part in IGNORED_DIRS for part in path.parts) or pathlib.Path(rel).suffix.lower() not in TEXT_SUFFIXES:
            continue
        full = repo / rel
        if not full.is_file():
            continue
        try:
            content = full.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        block = f"\n--- FILE: {rel} ---\n{content}\n"
        if total + len(block) > max_chars:
            remaining = max_chars - total
            if remaining > 500:
                chunks.append(block[:remaining])
                total += remaining
            break
        chunks.append(block)
        total += len(block)
        used += 1
        if used >= max_files:
            break
    return "".join(chunks) or "(No eligible tracked text files found.)"


def openai_text(client: OpenAI, model: str, prompt: str) -> str:
    result = client.responses.create(model=model, input=prompt)
    return (result.output_text or "").strip()


def claude_text(client: Anthropic, model: str, prompt: str) -> str:
    result = client.messages.create(
        model=model,
        max_tokens=12000,
        messages=[{"role": "user", "content": prompt}],
    )
    return "\n".join(block.text for block in result.content if getattr(block, "type", None) == "text").strip()


def deepseek_text(client: OpenAI, model: str, prompt: str) -> str:
    result = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1,
    )
    return (result.choices[0].message.content or "").strip()


def extract_diff(text: str) -> str:
    # Prefer a fenced diff, otherwise accept a raw unified diff.
    if "```diff" in text:
        return text.split("```diff", 1)[1].split("```", 1)[0].strip() + "\n"
    if text.lstrip().startswith(("diff --git ", "--- ")):
        return text.strip() + "\n"
    return ""


def main() -> None:
    load_dotenv()
    parser = argparse.ArgumentParser(description="GPT planner -> Claude coder -> DeepSeek reviewer")
    parser.add_argument("--repo", required=True, type=pathlib.Path)
    parser.add_argument("--task", required=True)
    parser.add_argument("--apply-reviewed", action="store_true", help="Apply only if DeepSeek returns APPROVE and git apply --check passes")
    args = parser.parse_args()
    repo = args.repo.resolve()
    if not repo.is_dir() or run_git(repo, "rev-parse", "--is-inside-work-tree", check=False).strip() != "true":
        raise SystemExit("--repo must point to an existing Git working tree")

    required = ["OPENAI_API_KEY", "ANTHROPIC_API_KEY", "DEEPSEEK_API_KEY", "OPENAI_MODEL", "ANTHROPIC_MODEL", "DEEPSEEK_MODEL"]
    missing = [key for key in required if not os.getenv(key)]
    if missing:
        raise SystemExit("Missing environment variables: " + ", ".join(missing) + ". Copy .env.example to .env and configure them.")

    run_id = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:6]
    out = pathlib.Path("runs") / run_id
    out.mkdir(parents=True, exist_ok=True)
    context = collect_context(repo, int(os.getenv("AGENT_HUB_MAX_FILES", "60")), int(os.getenv("AGENT_HUB_MAX_CHARS", "100000")))
    status = run_git(repo, "status", "--short")

    gpt = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
    claude = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    deepseek = OpenAI(api_key=os.environ["DEEPSEEK_API_KEY"], base_url="https://api.deepseek.com")

    plan_prompt = f"""You are GPT, the technical coordinator. Analyze the task and repository context. Return a concise implementation plan, constraints, risks, and acceptance tests. Do not write code yet.\nTASK:\n{args.task}\nGIT STATUS:\n{status or '(clean)'}\nREPOSITORY CONTEXT:\n{context}"""
    plan = openai_text(gpt, os.environ["OPENAI_MODEL"], plan_prompt)
    (out / "01-plan.md").write_text(plan, encoding="utf-8")

    coder_prompt = f"""You are Claude, the implementation agent. Implement the task from this plan. Return ONLY a valid unified git diff in a ```diff fenced block. Do not include explanations outside it. Do not change unrelated files, do not add secrets, and preserve project conventions. If the task cannot safely be implemented from the available context, return an empty diff and explain why in a separate ```text block.\nTASK: {args.task}\nPLAN:\n{plan}\nREPOSITORY CONTEXT:\n{context}"""
    coder_output = claude_text(claude, os.environ["ANTHROPIC_MODEL"], coder_prompt)
    (out / "02-claude-response.md").write_text(coder_output, encoding="utf-8")
    diff = extract_diff(coder_output)
    if not diff:
        (out / "STATUS.txt").write_text("No valid unified diff was produced. Nothing applied.\n", encoding="utf-8")
        print(f"No patch generated. Review: {out}")
        return
    patch_path = out / "03-proposed.patch"
    patch_path.write_text(diff, encoding="utf-8")

    review_prompt = f"""You are DeepSeek, an independent senior code reviewer. Review the proposed patch against the task and plan. Focus on correctness, regressions, security, ABI/platform compatibility, and missing tests. Start your response with exactly one verdict: APPROVE or REJECT. APPROVE only if the patch is safe and coherent; otherwise REJECT and list concrete blockers. Do not rewrite the patch.\nTASK: {args.task}\nPLAN:\n{plan}\nPATCH:\n{diff}\nREPOSITORY CONTEXT:\n{context}"""
    review = deepseek_text(deepseek, os.environ["DEEPSEEK_MODEL"], review_prompt)
    (out / "04-deepseek-review.md").write_text(review, encoding="utf-8")

    verdict = review.lstrip().split(maxsplit=1)[0].strip("*`:# ").upper() if review.strip() else "REJECT"
    applied = False
    if args.apply_reviewed and verdict == "APPROVE":
        check = subprocess.run(["git", "apply", "--check", str(patch_path.resolve())], cwd=repo, text=True, capture_output=True)
        if check.returncode == 0:
            subprocess.run(["git", "apply", str(patch_path.resolve())], cwd=repo, check=True)
            applied = True
        else:
            (out / "APPLY_ERROR.txt").write_text(check.stderr, encoding="utf-8")
    state = "APPLIED" if applied else ("REVIEW_APPROVED_NOT_APPLIED" if verdict == "APPROVE" else "REVIEW_REJECTED_NOT_APPLIED")
    (out / "STATUS.txt").write_text(state + "\n", encoding="utf-8")
    print(f"Run: {out}\nReviewer verdict: {verdict}\nPatch applied: {applied}\nNo push or merge was performed.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"agent-hub error: {exc}", file=sys.stderr)
        raise