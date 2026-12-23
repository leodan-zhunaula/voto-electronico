# Persona 2: identity-jrv-service

**Tu responsabilidad:** Autenticación, roles, estados de la JRV y habilitación de electores.

**Tus requisitos** (texto en `specs/REQUISITOS.md`)
- RF: RF-23, RF-24, RF-28, RF-29, RF-30, RF-31, RF-32, RF-36, RF-37, RF-38, RF-39
- RNF: RNF-07
- CA: CA-02

## Tus archivos
- `specs/servicios/identity-jrv-service.md`
- `specs/contracts/openapi/identity-jrv-service.yaml`
- `src/backend/services/identity-jrv-service/` (tu código, más adelante)

`persona-2-identity-jrv.zip` es una copia para leer. **Los cambios se hacen en el repositorio**, con un PR.

## Qué entregar ahora (todavía no hay código)
1. Ficha actualizada y preguntas respondidas.
2. OpenAPI, schemas y ejemplos revisados, con casos de error y datos ficticios.
3. Modelo de datos en `specs/sistema/db-diagrams/`.
4. Lista de cambios que necesitas de otros o de la base: qué, por qué y a quién afecta.
5. Plan de pruebas de tus RF y CA.

Empieza por: Login, tokens de servicio y clave pública.

## Trabajo individual
- Para la especificación usa **SDD**: rama `contract/<servicio>-<tema>`, cambia `specs/`, valida y abre un PR.
- Para programar, después, usa **ODD**: rama `feat/<servicio>-<tema>` y, si es sustancial, `odd/tasks/<servicio>-<tema>.md`.
- Si usas un agente de IA, haz que lea `AGENTS.md` e indícale tu servicio.

## Trabajo en equipo
- Tus proveedores y consumidores están en `specs/sistema/DEPENDENCY_MATRIX.md`.
- Revisan tus PR: P3, además de Persona 8.
- No edites contratos comunes ni archivos de otro dueño: pide el cambio en un issue o en el PR.
- Mientras otro servicio no exista, trabaja contra sus ejemplos (mocks).

Se acepta cuando el validador pasa, tus consumidores dan el visto bueno y no quedan preguntas propias sin respuesta o sin fecha.
