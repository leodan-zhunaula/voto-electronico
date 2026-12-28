# Auditoría y privacidad

**Estado:** `APPROVED` (Persona 8) · Versión 1.0.0 · 2026-12-28

Registro append-only por servicio: `actor` (sub o `svc:`), `accion`, `entidad`, `entidad_id`, `resultado`, `creado_en`, `request_id`. Cubre administración, configuración, actas, OCR, revisiones, cierres y publicación. Versiones y hashes no se sobrescriben.

## Prohibiciones
- Sin contraseñas, claves, tokens, `codigo_cabina`, firmas ni selecciones.
- `ballot-service`: sin bitácora por sufragio; sin `log_statement` en `db-urna`; `track_commit_timestamp = off`.
- `identity`: no auditar habilitaciones ni firmas con `elector_ref` y hora. `expira_en` pasa a `NULL` al firmar.
- Proxy y servidor: sin registros de acceso en `/cabina/*` ni `/urna/*`, y sin métricas de esas rutas (N26): la hora en ambos permitiría correlacionar.
- `conteo-control` solo responde tras el cierre.
