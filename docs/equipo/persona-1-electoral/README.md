# Persona 1: electoral-service

**Tu responsabilidad:** Catálogos, configuración del proceso, papeletas, padrón base y mesas.

**Tus requisitos** (texto en `specs/REQUISITOS.md`)
- RF: RF-01, RF-02, RF-03, RF-04, RF-05, RF-06, RF-07, RF-08, RF-09, RF-10, RF-11, RF-12, RF-13, RF-14, RF-15, RF-16, RF-17, RF-18, RF-19, RF-20, RF-21, RF-22, RF-26, RF-27
- RNF: ninguno asignado directamente
- CA: CA-01, CA-13, CA-14, CA-15, CA-16

## Tus archivos
- `specs/servicios/electoral-service.md`
- `specs/contracts/openapi/electoral-service.yaml`
- `src/backend/services/electoral-service/` (tu código, más adelante)

`persona-1-electoral.zip` es una copia para leer. **Los cambios se hacen en el repositorio**, con un PR.

## Qué entregar ahora (todavía no hay código)
1. Ficha actualizada y preguntas respondidas.
2. OpenAPI, schemas y ejemplos revisados, con casos de error y datos ficticios.
3. Modelo de datos en `specs/sistema/db-diagrams/`.
4. Lista de cambios que necesitas de otros o de la base: qué, por qué y a quién afecta.
5. Plan de pruebas de tus RF y CA.

Empieza por: El schema de papeletas (lo esperan P2, P3, P4 y P6).

## Trabajo individual
- Para la especificación usa **SDD**: rama `contract/<servicio>-<tema>`, cambia `specs/`, valida y abre un PR.
- Para programar, después, usa **ODD**: rama `feat/<servicio>-<tema>` y, si es sustancial, `odd/tasks/<servicio>-<tema>.md`.
- Si usas un agente de IA, haz que lea `AGENTS.md` e indícale tu servicio.

## Trabajo en equipo
- Tus proveedores y consumidores están en `specs/sistema/DEPENDENCY_MATRIX.md`.
- Revisan tus PR: P2, P3, P4, además de Persona 8.
- No edites contratos comunes ni archivos de otro dueño: pide el cambio en un issue o en el PR.
- Mientras otro servicio no exista, trabaja contra sus ejemplos (mocks).

Se acepta cuando el validador pasa, tus consumidores dan el visto bueno y no quedan preguntas propias sin respuesta o sin fecha.
