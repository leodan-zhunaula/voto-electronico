# Persona 5: ocr-service y assistant-service

**Tu responsabilidad:** Lectura de actas con IA y, opcional, el asistente.

**Tus requisitos** (texto en `specs/REQUISITOS.md`)
- RF: RF-50, RF-51, RF-52, RF-53, RF-55, RF-57
- RNF: ninguno asignado directamente
- CA: CA-06, CA-07

## Tus archivos
- `specs/servicios/ocr-service.md`
- `specs/contracts/openapi/ocr-service.yaml`
- `src/backend/services/ocr-service/` (tu código, más adelante)
- `specs/servicios/assistant-service.md`
- `specs/contracts/openapi/assistant-service.yaml`
- `src/backend/services/assistant-service/` (tu código, más adelante)

`persona-5-ocr.zip` es una copia para leer. **Los cambios se hacen en el repositorio**, con un PR.

## Qué entregar ahora (todavía no hay código)
1. Ficha actualizada y preguntas respondidas.
2. OpenAPI, schemas y ejemplos revisados, con casos de error y datos ficticios.
3. Modelo de datos en `specs/sistema/db-diagrams/`.
4. Lista de cambios que necesitas de otros o de la base: qué, por qué y a quién afecta.
5. Plan de pruebas de tus RF y CA.

Empieza por: La lectura y la evaluación de la IA.

## Trabajo individual
- Para la especificación usa **SDD**: rama `contract/<servicio>-<tema>`, cambia `specs/`, valida y abre un PR.
- Para programar, después, usa **ODD**: rama `feat/<servicio>-<tema>` y, si es sustancial, `odd/tasks/<servicio>-<tema>.md`.
- Si usas un agente de IA, haz que lea `AGENTS.md` e indícale tu servicio.

## Trabajo en equipo
- Tus proveedores y consumidores están en `specs/sistema/DEPENDENCY_MATRIX.md`.
- Revisan tus PR: P4, P6, además de Persona 8.
- No edites contratos comunes ni archivos de otro dueño: pide el cambio en un issue o en el PR.
- Mientras otro servicio no exista, trabaja contra sus ejemplos (mocks).

Se acepta cuando el validador pasa, tus consumidores dan el visto bueno y no quedan preguntas propias sin respuesta o sin fecha.
