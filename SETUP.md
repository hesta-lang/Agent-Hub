# Configuración

## 1. Crear claves API

Genera una clave independiente en los paneles de desarrollador de OpenAI, Anthropic y DeepSeek. Cada servicio factura su API por separado de las suscripciones de chat.

## 2. Añadir secretos a GitHub

En Settings → Secrets and variables → Actions → New repository secret crea `OPENAI_API_KEY`, `ANTHROPIC_API_KEY` y `DEEPSEEK_API_KEY`.

No compartas las claves en esta conversación ni las guardes en el código.

## 3. Configurar modelos

En Settings → Secrets and variables → Actions → Variables crea `OPENAI_MODEL`, `ANTHROPIC_MODEL` y `DEEPSEEK_MODEL`. Usa identificadores habilitados en cada cuenta API. El nombre GPT-6 de la aplicación ChatGPT no demuestra acceso API a un identificador concreto.

## 4. Ejecutar

Abre Actions → Multi-agent coding task → Run workflow. Escribe la tarea y ejecuta. Descarga el artefacto generado y revisa el plan, diff y auditoría antes de aplicar cambios.

## 5. Ejecución local

Instala Python 3.11+, Git y dependencias con `pip install -e .`. Copia `.env.example` a `.env`, rellena las claves localmente y ejecuta el módulo. Nunca subas `.env`.

El workflow tiene permisos `contents: read`; no escribe ramas, no crea commits ni abre PR.