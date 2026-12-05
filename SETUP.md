# Configuración

## 1. Claves API

Crea una clave de OpenAI y otra de Anthropic. Cada API se factura por separado de las suscripciones de ChatGPT o Claude.

## 2. Secretos de GitHub

En Settings → Secrets and variables → Actions → New repository secret crea:

- `OPENAI_API_KEY`
- `ANTHROPIC_API_KEY`

No compartas las claves en conversaciones ni las guardes en el repositorio.

## 3. Variables de modelos

En Settings → Secrets and variables → Actions → Variables crea:

- `OPENAI_MODEL` = `gpt-6.2-astra`
- `ANTHROPIC_MODEL` = `claude-opus-5-5`

Los identificadores deben estar habilitados en las respectivas cuentas API. Si un proveedor devuelve un error de modelo no encontrado o sin acceso, verifica el catálogo y el acceso de esa cuenta.

## 4. Ejecutar

Abre Actions → GPT + Claude Agent Hub → Run workflow. Escribe una tarea y ejecuta. Descarga el artefacto generado y revisa el plan, el diff y la auditoría antes de aplicar cambios.

## 5. Ejecución local

Instala Python 3.11+, Git y dependencias con `pip install -e .`. Copia `.env.example` a `.env`, rellena las claves localmente y ejecuta el módulo. Nunca subas `.env`.

El workflow tiene permisos `contents: read`; no escribe ramas, no crea commits ni abre PR.
