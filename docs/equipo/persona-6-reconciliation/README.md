# Persona 6: reconciliation-service

**Tu responsabilidad:** Cotejo, revisiones, cierre definitivo y evento.

**Tus requisitos** (texto en `specs/REQUISITOS.md`)
- RF: RF-49, RF-54, RF-55, RF-56, RF-58, RF-59, RF-60, RF-61, RF-62, RF-63, RF-64, RF-65, RF-74
- RNF: ninguno asignado directamente
- CA: CA-06, CA-07, CA-08, CA-09

## Tus archivos
- `specs/servicios/reconciliation-service.md`
- `specs/contracts/openapi/reconciliation-service.yaml`
- `src/backend/services/reconciliation-service/` (tu código, más adelante)

`persona-6-reconciliation.zip` es una copia para leer. **Los cambios se hacen en el repositorio**, con un PR.

## Qué entregar ahora (todavía no hay código)
1. Ficha actualizada y preguntas respondidas.
2. OpenAPI, schemas y ejemplos revisados, con casos de error y datos ficticios.
3. Modelo de datos en `specs/sistema/db-diagrams/`.
4. Lista de cambios que necesitas de otros o de la base: qué, por qué y a quién afecta.
5. Plan de pruebas de tus RF y CA.

Empieza por: El cotejo, la verificación y el evento.

## Trabajo individual
- Para la especificación usa **SDD**: rama `contract/<servicio>-<tema>`, cambia `specs/`, valida y abre un PR.
- Para programar, después, usa **ODD**: rama `feat/<servicio>-<tema>` y, si es sustancial, `odd/tasks/<servicio>-<tema>.md`.
- Si usas un agente de IA, haz que lea `AGENTS.md` e indícale tu servicio.

## Trabajo en equipo
- Tus proveedores y consumidores están en `specs/sistema/DEPENDENCY_MATRIX.md`.
- Revisan tus PR: P2, P7, además de Persona 8.
- No edites contratos comunes ni archivos de otro dueño: pide el cambio en un issue o en el PR.
- Mientras otro servicio no exista, trabaja contra sus ejemplos (mocks).

Se acepta cuando el validador pasa, tus consumidores dan el visto bueno y no quedan preguntas propias sin respuesta o sin fecha.
