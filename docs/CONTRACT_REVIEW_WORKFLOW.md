# Cómo cambiar un contrato

1. Rama `contract/<servicio>-<tema>`.
2. Cambia schema, OpenAPI y ejemplo juntos.
3. `python tools/validar_contratos.py` y `pytest tests` sin errores.
4. Describe el impacto en el PR y anótalo en `CONTRACT_CHANGELOG.md`.

## Fases
Reglas de SDD flexible y ODD: [`AGENTS.md`](../AGENTS.md#dos-fases).
