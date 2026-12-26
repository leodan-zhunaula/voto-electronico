# Eventos

**Estado:** `IN_REVIEW` · Versión 1.0.0-draft · 2026-12-23

Único evento v1: `JRV_CERRADA_DEFINITIVA` (`schemas/evento-jrv-cerrada-definitiva.schema.json`, ejemplo `examples/evento-jrv001.json`).

Campos de v1.6 (`evento_id`, `tipo`, `secuencia`, `proceso_id`, `jrv_id`, `territorio`, `version`, `papeletas`, `emitido_en`) más `evento_version`, `productor` y, por papeleta, `modalidad`, `validos` y `marcas_validas`. `etiqueta` va dentro de `opciones` (D1). El formato en inglés (`event_id`, `occurred_at`, …) queda descartado.

## Publicación
- El cierre y la fila de `outbox_events` se guardan en la misma transacción.
- Asignar `secuencia` bajo un bloqueo transaccional (`pg_advisory_xact_lock`) para que no se vea la 18 antes que la 17.
- Vía normal: `POST /eventos` a `results-service` con token de servicio. Reintentos 1, 2, 4, 8… s hasta un máximo de 60 s, sin descartar (sin cola de fallidos en v1). Excepción: `409` o `422` marcan la fila `BLOQUEADO` con alerta y no se reintentan (ADR-007). `409 VERSION_OBSOLETA` la marca `DESCARTADO`, sin alerta.
- Recuperación: `GET /eventos?desde=<secuencia>`. Solo esta consulta avanza `sync_state.ultima_secuencia`; puede haber huecos en la numeración.

## Consumo
- `version = 1` es el cierre ordinario. `version > 1` solo con `resolucion_extraordinaria_ref` (RF-74): **reemplaza** los totales de la mesa, nunca los suma.
- Una versión menor que la ya aplicada no se suma ni reemplaza: `409 VERSION_OBSOLETA`, también al recuperar con `GET /eventos` (se ignora y avanza la secuencia).
- Cada papeleta lleva `dignidad_id` o `pregunta_id` y `archivo_publico_id` (RF-70, RF-71).
- Idempotencia por `(proceso_id, jrv_id, version)`. Nuevo: `201`. Repetido idéntico: `200 {"duplicado":true}`. Misma clave con otro contenido: `409` (guardar `payload_hash`).
- Se valida contra el schema antes de sumar; todo en una transacción.

Sin identidad, padrón ni votos individuales.
