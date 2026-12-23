# Persona 5: ocr-service y assistant-service

**Tu responsabilidad:** Lectura de actas con IA y, opcional, el asistente.

**Tus requisitos** (texto en [`REQUISITOS.md`](../../REQUISITOS.md))
- RF: RF-50, RF-51, RF-52, RF-53, RF-55, RF-57
- RNF: ninguno asignado directamente
- CA: CA-06, CA-07

## Esta carpeta
| Archivo | Qué es |
|---|---|
| `ficha.md` | Responsabilidad, endpoints y reglas |
| `openapi.yaml` | Tu API |
| `schemas/`, `examples/` | Campos de tus datos y ejemplos ficticios |
| `datos.md` | Modelo de tu base |

Edita aquí y abre un PR. Lo común (errores, JWT, convenciones) está en [`../../contracts/`](../../contracts/README.md). El código irá en `src/backend/services/ocr-service/`.

## Primera entrega: revisar el borrador
1. Ficha actualizada y preguntas respondidas.
2. `openapi.yaml`, `schemas/` y `examples/` revisados, con casos de error y datos ficticios.
3. Modelo de datos en `datos.md`.
4. Lista de cambios que necesitas de otros o de la base: qué, por qué y a quién afecta.
5. Plan de pruebas de tus RF y CA.

Empieza por: La lectura y la evaluación de la IA.

## Trabajo individual
- **Fase 1, SDD flexible:** revisa tu especificación, haz las primeras implementaciones y ajusta ambas a la vez.
- **Fase 2, ODD:** sigue el desarrollo; si el cambio es sustancial, regístralo en `odd/tasks/<servicio>-<tema>.md`.
- Si usas un agente de IA, haz que lea `AGENTS.md` e indícale tu servicio.

## Trabajo en equipo
- Tus proveedores y consumidores están en `specs/sistema/DEPENDENCY_MATRIX.md`.
- Revisan tus PR: P4, P6, además de Persona 8.
- No edites contratos comunes ni archivos de otro dueño: pide el cambio en un issue o en el PR.
- Mientras otro servicio no exista, trabaja contra sus ejemplos (mocks).

Se acepta cuando el validador pasa, tus consumidores dan el visto bueno y no quedan preguntas propias sin respuesta o sin fecha.
