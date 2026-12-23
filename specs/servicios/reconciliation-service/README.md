# Persona 6: reconciliation-service

**Tu responsabilidad:** Cotejo, revisiones, cierre definitivo y evento.

**Tus requisitos** (texto en [`REQUISITOS.md`](../../REQUISITOS.md))
- RF: RF-49, RF-54, RF-55, RF-56, RF-58, RF-59, RF-60, RF-61, RF-62, RF-63, RF-64, RF-65, RF-74
- RNF: ninguno asignado directamente
- CA: CA-06, CA-07, CA-08, CA-09

## Esta carpeta
| Archivo | Qué es |
|---|---|
| `ficha.md` | Responsabilidad, endpoints y reglas |
| `openapi.yaml` | Tu API |
| `schemas/`, `examples/` | Campos de tus datos y ejemplos ficticios |
| `datos.md` | Modelo de tu base |

Edita aquí y abre un PR. Lo común (errores, JWT, convenciones) está en [`../../contracts/`](../../contracts/README.md). El código irá en `src/backend/services/reconciliation-service/`.

## Primera entrega: revisar el borrador
1. Ficha actualizada y preguntas respondidas.
2. `openapi.yaml`, `schemas/` y `examples/` revisados, con casos de error y datos ficticios.
3. Modelo de datos en `datos.md`.
4. Lista de cambios que necesitas de otros o de la base: qué, por qué y a quién afecta.
5. Plan de pruebas de tus RF y CA.

Empieza por: El cotejo, la verificación y el evento.

## Trabajo individual
- **Fase 1, SDD flexible:** revisa tu especificación, haz las primeras implementaciones y ajusta ambas a la vez.
- **Fase 2, ODD:** sigue el desarrollo; si el cambio es sustancial, regístralo en `odd/tasks/<servicio>-<tema>.md`.
- Si usas un agente de IA, haz que lea `AGENTS.md` e indícale tu servicio.

## Trabajo en equipo
- Tus proveedores y consumidores están en `specs/sistema/DEPENDENCY_MATRIX.md`.
- Revisan tus PR: P2, P7, además de Persona 8.
- No edites contratos comunes ni archivos de otro dueño: pide el cambio en un issue o en el PR.
- Mientras otro servicio no exista, trabaja contra sus ejemplos (mocks).

Se acepta cuando el validador pasa, tus consumidores dan el visto bueno y no quedan preguntas propias sin respuesta o sin fecha.
