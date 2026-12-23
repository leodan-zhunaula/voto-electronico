# Persona 8: coordinación e integración

**Tu responsabilidad:** Arquitectura, integración, contratos comunes y revisión de PR.

**Tus requisitos** (texto en `specs/REQUISITOS.md`)
- RF: ninguno asignado directamente
- RNF: RNF-01, RNF-02, RNF-03, RNF-04, RNF-09, RNF-10
- CA: CA-03, CA-10

## Tus archivos
- Todo `specs/`, `tools/`, `odd/` y `src/backend/packages/`
- `specs/servicios/coordinacion.md`

`persona-8-coordinacion.zip` es una copia para leer. **Los cambios se hacen en el repositorio**, con un PR.

## Qué entregar ahora (todavía no hay código)
1. Ficha actualizada y preguntas respondidas.
2. OpenAPI, schemas y ejemplos revisados, con casos de error y datos ficticios.
3. Modelo de datos en `specs/sistema/db-diagrams/`.
4. Lista de cambios que necesitas de otros o de la base: qué, por qué y a quién afecta.
5. Plan de pruebas de tus RF y CA.

Empieza por: Recoger los PR y resolver incompatibilidades.

## Trabajo individual
- Para la especificación usa **SDD**: rama `contract/<servicio>-<tema>`, cambia `specs/`, valida y abre un PR.
- Para programar, después, usa **ODD**: rama `feat/<servicio>-<tema>` y, si es sustancial, `odd/tasks/<servicio>-<tema>.md`.
- Si usas un agente de IA, haz que lea `AGENTS.md` e indícale tu servicio.

## Trabajo en equipo
- Tus proveedores y consumidores están en `specs/sistema/DEPENDENCY_MATRIX.md`.
- Revisan tus PR: los dueños afectados, además de Persona 8.
- No edites contratos comunes ni archivos de otro dueño: pide el cambio en un issue o en el PR.
- Mientras otro servicio no exista, trabaja contra sus ejemplos (mocks).

Se acepta cuando el validador pasa, tus consumidores dan el visto bueno y no quedan preguntas propias sin respuesta o sin fecha.
