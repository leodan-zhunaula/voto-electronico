# Cómo cambiar un contrato

1. Rama `contract/<servicio>-<tema>`.
2. Cambia schema, OpenAPI y ejemplo juntos.
3. `python tools/validar_contratos.py` sin errores.
4. Describe el impacto en el PR y anótalo en `CONTRACT_CHANGELOG.md`.

## Cuánta revisión pide
La exigencia depende del impacto del cambio.

| Cambio | Cómo | Revisa |
|---|---|---|
| Menor y compatible (redacción, ejemplos, campo opcional, detalle interno) | Especificación y código en el mismo PR | El dueño |
| Afecta a otro servicio (ruta, campo obligatorio, estado, error, evento) | PR de especificación primero; luego el código | Consumidores y Persona 8 |
| Cambia límites, privacidad o una decisión aprobada | PR de especificación y ADR | Persona 8 |

- Una especificación puede empezar corta y completarse mientras se aprende.
- Se puede prototipar contra una especificación `DRAFT` o `IN_REVIEW`, sabiendo que puede cambiar.
- Lo que no vale: que código fusionado y `specs/` digan cosas distintas.
- Todo cambio de contrato se anota en `docs/CONTRACT_CHANGELOG.md` y pasa `python tools/validar_contratos.py`.

La implementación y el refactor siguen ODD ([`odd/README.md`](../odd/README.md)).
