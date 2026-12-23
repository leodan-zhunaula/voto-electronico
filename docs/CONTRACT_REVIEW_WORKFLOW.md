# Cómo cambiar un contrato

1. Rama `contract/<servicio>-<tema>`.
2. Cambia schema, OpenAPI y ejemplo juntos.
3. `python tools/validar_contratos.py` sin errores.
4. Describe el impacto en el PR y anótalo en `CONTRACT_CHANGELOG.md`.

## Dos fases
| Fase | Cuándo | Cómo se trabaja |
|---|---|---|
| 1. **SDD flexible** | Primeras implementaciones y cambios sobre el borrador base | Se parte de `specs/`, se ajusta lo necesario y se implementa. Sin ceremonia estricta: especificación y código pueden ir en el mismo PR |
| 2. **ODD** | El desarrollo posterior, ya con la base asentada | La ceremonia crece con el tamaño y el riesgo del cambio |

La fase 1 termina cuando la primera versión de cada servicio cumple su contrato y sus consumidores pueden usarlo. Persona 8 lo anuncia.

En las dos fases:
- `specs/` debe decir lo mismo que el código fusionado.
- Si un cambio afecta a otro servicio, avísale a su dueño en el PR.
- Cambiar límites entre servicios, privacidad o una decisión aprobada requiere un ADR en `specs/sistema/adr/` y a Persona 8.
- Los cambios de contrato se anotan en `CONTRACT_CHANGELOG.md` y `python tools/validar_contratos.py` debe pasar.
