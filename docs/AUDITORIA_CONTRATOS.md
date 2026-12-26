# Auditoría de contratos y ADR

**Estado:** `DRAFT` · Commit auditado `e33ba0b` (2026-12-23) · Fecha 2026-12-26

## Alcance
El repositorio tiene especificaciones, dos SQL de urna y carpetas vacías. **No hay código de servicios, `docker-compose.yml`, `init.sql`, migraciones ni pruebas.** El aislamiento solo se puede auditar en papel.

Verificado: `python tools/validar_contratos.py` pasa (131 schemas, 147 ejemplos, 8 OpenAPI, 74 RF / 10 RNF / 16 CA). Los schemas usan `snake_case` y son estrictos. El SQL de urna se probó en un PostgreSQL 16 temporal.

## Listo
- 7 servicios + `assistant-service`, cada uno con ficha, OpenAPI, schemas y ejemplos.
- `/api/v1` solo en `servers.url`; envelope único; `selecciones: []` en BLANCO y NULO.
- Urna sin autoincrementos, fechas de voto, `sub` ni IP en el esquema.
- D1–D9 y N1–N8 registradas. Los contratos y ADR siguen **sin aprobar**.

## Bloqueantes
| # | Hallazgo | Evidencia | Corrección | Dueño |
|---|---|---|---|---|
| B1 | La urna no puede contar papeletas en multiselección: `votos` tiene una fila por `opcion_id` y nada que agrupe las marcas de una papeleta. No se puede obtener `validos` (72) frente a `marcas_validas` (130). Afecta RF-41 y CA-05 | `urna_schema.sql`, `snapshot-jrv001-asamb.json` | ADR-010 §4 | P3 |
| B2 | Tras el primer cierre, un rol de aplicación que no sea dueño pierde `SELECT/INSERT`: el `DROP` + `RENAME` no conserva permisos ni nombres de índices | Prueba: `has_table_privilege` = false | ADR-010 §3 | P3 |
| B3 | Con la configuración por defecto, un canje duplicado escribe en el log `hash_token`, huella, mesa y hora | Prueba sobre `pg.log` | ADR-010 §5 | P3, P8 |

## Incompleto
| # | Hallazgo | Acción |
|---|---|---|
| I1 | `urna_schema.sql` no tiene dónde guardar la copia de papeletas (I3) ni la clave pública de mesa (I4) | P3 añade las tablas |
| I2 | Nada impide `UPDATE`/`DELETE` sobre `snapshots` | Permisos mínimos o trigger (ADR-010 §5) |
| I3 | Las 8 fichas apuntan a `specs/contracts/examples/`; los ejemplos de servicio están en `specs/servicios/<svc>/examples/` | Corregir las rutas |
| I4 | No está definido cuándo `constancia.participo` es `true`. Identity solo sabe que firmó, no que la urna aceptó | Definir como «credencial firmada» y decirlo en la leyenda |
| I5 | No está definido cómo se calcula `payload_hash` del evento | ADR-007 |
| I6 | Outbox sin descarte: un `409` o `422` se reintentaría para siempre | ADR-007 |
| I7 | `/metrics` de `ballot-service` es público en la red interna; contadores consultados en serie revelan el ritmo de voto | ADR-010 §5 |
| I8 | `identity` conserva en `habilitaciones` el orden físico de las firmas | ADR-010 §6 |
| I9 | `POST /cabina/firmas` y `POST /conciliaciones/{id}/verificacion-firmas` no declaran `503` | Confirmar si dependen de algo externo a su base |
| I10 | Auto-aprobación: `ESTADOS.md` admite «403, 409» sin decir cuál | Fijar `403` por rol y `409 CONFLICTO_ESTADO` por mismo `sub` |

## Contradicciones con lo pedido
| Pedido | Lo que dice el repo | Recomendación |
|---|---|---|
| `CLUSTER votos USING votos_pkey` al cierre | D3 (decidida el 2026-12-23) lo sustituyó por reescritura | Mantener D3. En la prueba, `CLUSTER` reordenó las filas pero **conservó `xmin`**, que delata el orden. Además, tras un cierre el índice ya no se llama `votos_pkey` |
| Mismo token con otra papeleta → `409` | Solo con la mesa abierta. Tras el cierre responde `200` sin comparar, porque la huella se borra | Mantener el contrato y probar las dos fases |
| Estados `PARTICIPO` y `TOKEN_PERDIDO` | La habilitación es `EMITIDA/FIRMADA/VENCIDA`; `TOKEN_PERDIDO` es un tipo de incidente | No crear estados: `FIRMADA` ya impide re-habilitar |

## Privacidad: riesgo residual
Con la mesa **abierta**, `xmin` une cada credencial con sus votos y conserva el orden de llegada. Quien administre `db-urna` puede verlo. La reescritura lo elimina de las tablas, pero el WAL guarda cada `COMMIT` con hora, aunque `track_commit_timestamp=off`. No se puede afirmar anonimato absoluto (ADR-001).

## Estado tras las correcciones (2026-12-26, sin commit)
Las secciones anteriores describen `e33ba0b`.

| Tema | Estado |
|---|---|
| Urna: multiselección, permisos tras el cierre, log con `hash_token` | Corregido en SQL, configuración y ADR-010; probado en PostgreSQL 16 |
| Snapshots inmutables, tablas de papeletas y clave pública | Añadidas en `urna_schema.sql` |
| Ejemplos con cifras imposibles; asambleístas multiselección | Corregidos; el validador comprueba los límites |
| Reglas 422, `participo`, outbox 409/422, 503 y 404 sin declarar | Especificado; falta implementarlo en los servicios |
| Orden de las firmas en `identity` | Decidido (N11); falta implementarlo |
| Operador que intenta revisar o aprobar su acta | Decidido: 403 |
