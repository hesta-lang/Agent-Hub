# GPT + Claude + DeepSeek Agent Hub

Orquestador multiagente para tareas de desarrollo:

1. GPT analiza la tarea y redacta el plan.
2. Claude implementa y devuelve un parche unificado.
3. DeepSeek revisa el parche de forma independiente y puede rechazarlo.
4. Los informes y el parche se guardan como artefactos de GitHub Actions.

**Por defecto no se modifica, confirma, publica ni fusiona código.**

## Requisitos

- Python 3.11+
- Git
- Claves API independientes de OpenAI, Anthropic y DeepSeek
- Identificadores de modelos habilitados en cada cuenta API

Las suscripciones de ChatGPT y Claude no incluyen necesariamente créditos API. El identificador de modelo de OpenAI debe verificarse en tu panel de API; no se deduce del modelo que aparece en la aplicación ChatGPT.

## Ejecución local

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp .env.example .env
# Completa .env localmente; nunca lo subas a GitHub.
python -m agent_hub --repo /ruta/al/repositorio --task "Describe el cambio"
```

## GitHub Actions

Configura los secretos `OPENAI_API_KEY`, `ANTHROPIC_API_KEY` y `DEEPSEEK_API_KEY` en Settings → Secrets and variables → Actions. Configura `OPENAI_MODEL`, `ANTHROPIC_MODEL` y `DEEPSEEK_MODEL` como variables con identificadores disponibles para tus cuentas. Después ejecuta Actions → Multi-agent coding task → Run workflow.

El workflow solo lee el repositorio y sube un artefacto con el plan, la respuesta de Claude, el parche y la revisión de DeepSeek. No aplica ni publica cambios.

## Seguridad

- No pegues claves API en conversaciones, archivos del repositorio o artefactos.
- No concedas a los modelos tokens de escritura de GitHub.
- Revisa el parche y ejecuta pruebas del proyecto antes de aplicarlo manualmente en una rama.
- La aprobación de DeepSeek no garantiza que el código sea correcto.

Consulta [SETUP.md](SETUP.md) y [ARCHITECTURE.md](ARCHITECTURE.md).