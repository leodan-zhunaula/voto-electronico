# ODD (Organic Driven Development)

Se usa para **implementar y refactorizar**. Para definir o cambiar la especificación se usa SDD flexible (`specs/`). Reglas para agentes: [`AGENTS.md`](../AGENTS.md).

Referencia: [ODD en Gentle-AI](https://github.com/Gentleman-Programming/gentle-ai/blob/main/docs/usage.md#organic-driven-development-odd). Esa herramienta usa solo ODD; combinarlo con SDD es decisión de este equipo. No es obligatorio instalarla.

## Cuánta ceremonia
| Cambio | Qué se hace |
|---|---|
| Pequeño y de riesgo contenido | Código, pruebas y commit. Sin archivo |
| Sustancial (no se podría retomar solo con el pedido y el diff) | Archivo en `tasks/` antes del primer cambio de código |
| Alto riesgo (ver `AGENTS.md`) | Además, commit propio y revisión independiente |

El número de archivos no decide el tamaño.

## Archivo de seguimiento
Uno por funcionalidad: `odd/tasks/<servicio>-<tema>.md`, copiado de [`tasks/_plantilla.md`](tasks/_plantilla.md). Se actualiza mientras se trabaja para poder retomar. Una casilla marcada necesita evidencia. No reemplaza a `specs/`: la enlaza.
