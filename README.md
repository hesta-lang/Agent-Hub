# GPT + Claude Agent Hub

Orquestador de dos proveedores para tareas de desarrollo:

1. GPT analiza la tarea y redacta el plan.
2. Claude implementa y devuelve un parche unificado.
3. GPT revisa el parche de forma independiente y puede rechazarlo.
4. Los informes y el parche se guardan como artefactos de GitHub Actions.

**Por defecto no se modifica, confirma, publica ni fusiona código.**

## Requisitos

- Python 3.11+
- Git
- Claves API independientes de OpenAI y Anthropic
- Identificadores de modelos habilitados en ambas cuentas API

Las suscripciones de ChatGPT y Claude no incluyen necesariamente créditos API. El identificador del modelo usado en la aplicación ChatGPT no garantiza por sí solo acceso al mismo modelo en la API.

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

Configura los secretos `OPENAI_API_KEY` y `ANTHROPIC_API_KEY` en Settings → Secrets and variables → Actions. Configura las variables `OPENAI_MODEL` y `ANTHROPIC_MODEL`. Después ejecuta Actions → GPT + Claude Agent Hub → Run workflow.

El workflow solo lee el repositorio y sube un artefacto con el plan, la respuesta de Claude, el parche y la revisión de GPT. No aplica ni publica cambios.

## Seguridad

- No pegues claves API en conversaciones, archivos del repositorio o artefactos.
- No concedas a los modelos tokens de escritura de GitHub.
- Revisa el parche y ejecuta pruebas del proyecto antes de aplicarlo manualmente en una rama.
- La aprobación de GPT no garantiza que el código sea correcto.
- Los archivos que parecen contener credenciales o claves privadas se excluyen del contexto recopilado.

Consulta [SETUP.md](SETUP.md) y [ARCHITECTURE.md](ARCHITECTURE.md).
