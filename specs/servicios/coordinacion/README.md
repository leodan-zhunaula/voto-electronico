# Persona 8: coordinación e integración

**Tu responsabilidad:** Arquitectura, integración, contratos comunes y revisión de PR.

**Tus requisitos** (texto en [`REQUISITOS.md`](../../REQUISITOS.md))
- RF: ninguno asignado directamente
- RNF: RNF-01, RNF-02, RNF-03, RNF-04, RNF-09, RNF-10
- CA: CA-03, CA-10

## Tus archivos
`specs/contracts/`, `specs/sistema/`, `tools/`, `odd/`, `src/backend/packages/` y [`ficha.md`](ficha.md).

## Qué entregar ahora (todavía no hay código)
1. Ficha actualizada y preguntas respondidas.
2. `openapi.yaml`, `schemas/` y `examples/` revisados, con casos de error y datos ficticios.
3. Modelo de datos en `datos.md`.
4. Lista de cambios que necesitas de otros o de la base: qué, por qué y a quién afecta.
5. Plan de pruebas de tus RF y CA.

Empieza por: Recoger los PR y resolver incompatibilidades.

## Trabajo individual
- Para la especificación usa **SDD flexible**: rama `contract/<servicio>-<tema>`, cambia tu carpeta, valida y abre un PR. Lo menor y compatible puede ir junto con su código ([tabla](../../../AGENTS.md)).
- Para programar, después, usa **ODD**: rama `feat/<servicio>-<tema>` y, si es sustancial, `odd/tasks/<servicio>-<tema>.md`.
- Si usas un agente de IA, haz que lea `AGENTS.md` e indícale tu servicio.

## Trabajo en equipo
- Tus proveedores y consumidores están en `specs/sistema/DEPENDENCY_MATRIX.md`.
- Revisan tus PR: los dueños afectados, además de Persona 8.
- No edites contratos comunes ni archivos de otro dueño: pide el cambio en un issue o en el PR.
- Mientras otro servicio no exista, trabaja contra sus ejemplos (mocks).

Se acepta cuando el validador pasa, tus consumidores dan el visto bueno y no quedan preguntas propias sin respuesta o sin fecha.
