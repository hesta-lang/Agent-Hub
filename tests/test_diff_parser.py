from agent_hub import extract_diff


def test_extract_fenced_diff():
    source = "before\n```diff\ndiff --git a/a b/a\n--- a/a\n+++ b/a\n```\nafter"
    assert extract_diff(source).startswith("diff --git a/a b/a")


def test_reject_non_diff_text():
    assert extract_diff("I would change the code like this") == ""
