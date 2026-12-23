# Persona 7: results-service

**Tu responsabilidad:** Proyección y portal público de resultados.

**Tus requisitos** (texto en `specs/REQUISITOS.md`)
- RF: RF-66, RF-67, RF-68, RF-69, RF-70, RF-71, RF-72, RF-73, RF-74
- RNF: ninguno asignado directamente
- CA: CA-06, CA-10, CA-12

## Tus archivos
- `specs/servicios/results-service.md`
- `specs/contracts/openapi/results-service.yaml`
- `src/backend/services/results-service/` (tu código, más adelante)

`persona-7-results.zip` es una copia para leer. **Los cambios se hacen en el repositorio**, con un PR.

## Qué entregar ahora (todavía no hay código)
1. Ficha actualizada y preguntas respondidas.
2. OpenAPI, schemas y ejemplos revisados, con casos de error y datos ficticios.
3. Modelo de datos en `specs/sistema/db-diagrams/`.
4. Lista de cambios que necesitas de otros o de la base: qué, por qué y a quién afecta.
5. Plan de pruebas de tus RF y CA.

Empieza por: El consumo del evento y las vistas públicas.

## Trabajo individual
- Para la especificación usa **SDD**: rama `contract/<servicio>-<tema>`, cambia `specs/`, valida y abre un PR.
- Para programar, después, usa **ODD**: rama `feat/<servicio>-<tema>` y, si es sustancial, `odd/tasks/<servicio>-<tema>.md`.
- Si usas un agente de IA, haz que lea `AGENTS.md` e indícale tu servicio.

## Trabajo en equipo
- Tus proveedores y consumidores están en `specs/sistema/DEPENDENCY_MATRIX.md`.
- Revisan tus PR: P6, además de Persona 8.
- No edites contratos comunes ni archivos de otro dueño: pide el cambio en un issue o en el PR.
- Mientras otro servicio no exista, trabaja contra sus ejemplos (mocks).

Se acepta cuando el validador pasa, tus consumidores dan el visto bueno y no quedan preguntas propias sin respuesta o sin fecha.
