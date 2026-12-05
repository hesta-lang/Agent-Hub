# Arquitectura v0.2.0

| Agente | Proveedor | Función | Autoridad |
|---|---|---|---|
| Coordinador | OpenAI GPT | Analiza requisitos, planifica y define pruebas | No modifica archivos |
| Implementador | Anthropic Claude | Propone un parche unificado | No aplica ni publica cambios |
| Revisor | DeepSeek | Audita el parche y emite APPROVE/REJECT | Puede bloquear; no reescribe el parche |

## Secuencia

1. Recopilar un contexto limitado del árbol Git.
2. GPT redacta plan, riesgos y criterios de aceptación.
3. Claude genera un diff unificado.
4. DeepSeek revisa corrección, regresiones, seguridad y compatibilidad.
5. Guardar informes y parche en `runs/<id>/`.
6. No aplicar, confirmar, publicar ni fusionar por defecto.

## Límites

- Es un orquestador de API; no intercepta ni se conecta directamente a la conversación activa de ChatGPT.
- Cada proveedor requiere credenciales, cuota y facturación independientes.
- Los agentes solo comparten el contexto explícitamente enviado.
- Una revisión favorable no sustituye compilaciones ni pruebas de ejecución.

## Restricciones GTA SA Android

Para los mods del usuario: GTA SA Android 2.00, ABI `armeabi-v7a` (32 bits), AML Core 1.3.0+. No asumir compatibilidad ARM64, no reutilizar offsets de Android 2.10 en 2.00 y no incorporar hooks sin verificar firmas y ciclo de vida.