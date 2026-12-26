# ADR-007: REST y outbox

- **Estado:** `IN_REVIEW` (la decisión base). El detalle propuesto es `DRAFT`.
- **Contexto:** Cierres progresivos.
- **Decisión:** REST más outbox para un único evento; sin broker. **(sin cambios)**
- **Consecuencias:** Simple para cinco semanas.

## Detalle propuesto

### Outbox (reconciliation-service)
1. Cierre, `cierres_jrv` y fila de `outbox_events` en una transacción, con `secuencia` bajo `pg_advisory_xact_lock`.
2. El cuerpo se guarda al cerrar y se reenvía byte a byte (`evento_id` y `emitido_en` no cambian).
3. `201` y `200 {"duplicado":true}` marcan la fila entregada.
4. Red, `429` y `5xx`: reintento 1, 2, 4… hasta 60 s, sin descartar.
5. **Nuevo:** `409` y `422` dejan la fila en `BLOQUEADO` con alerta; reintentar no los arregla. Excepción: `409 VERSION_OBSOLETA` la marca `DESCARTADO`, sin reintento ni alerta. `401` renueva el token de servicio y reintenta.

### Consumo (results-service)
- Clave `(proceso_id, jrv_id, version)`.
- **Nuevo:** `payload_hash` = SHA-256 del JSON canónico (RFC 8785) del cuerpo completo.
- Inserción y suma en la misma transacción; la restricción `UNIQUE` resuelve dos entregas simultáneas.
- Precedencia: duplicado idéntico de una versión ya aplicada → `200`, aunque esté reemplazada; misma versión con otro contenido → `409 CONFLICTO_ESTADO`; versión nunca aplicada y menor que la vigente → `409 VERSION_OBSOLETA`; resto → se aplica (`version = n+1` reemplaza). Tabla en `EVENT_CONTRACT.md`, igual para `GET /eventos`.

### Idempotency-Key fuera de la urna
| Aspecto | Regla |
|---|---|
| Ámbito | `(servicio, ruta, actor, clave)` |
| Retención | 24 h; la unicidad de dominio es permanente |
| Concurrencia | Reservar la fila con `UNIQUE` antes de ejecutar; si está en curso, `409 IDEMPOTENCIA_EN_CONFLICTO` |
| Payload distinto | `409 IDEMPOTENCIA_EN_CONFLICTO` |
| Excepciones | Las de `IDEMPOTENCY_CONTRACT.md` |

### Nunca `hash(token)` como clave o header
`SHA-256(token)` es el identificador de la credencial en `db-urna`. En un header llega a proxies y logs con hora, y queda 24 h en `idempotency_keys`. Se mantiene D2 (ADR-008).

### Fallos
Un `503` de una dependencia no escribe estado de éxito: la operación queda como estaba y se puede repetir.

## Impacto
Cambia el comportamiento del outbox ante `409/422` y fija `payload_hash`. No cambia rutas ni schemas. Revisan P6, P7 y P8.
