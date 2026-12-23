# Datos de reconciliation-service (DRAFT)

- **v1.6:** conciliaciones, revisiones, outbox_events
- **Ajustes propuestos:** conciliaciones guarda proceso_id y jrv_id; nuevas correcciones y verificaciones_firma; nuevas cierres_jrv UNIQUE(proceso_id, jrv_id), idempotency_keys, auditoria

Sin claves foráneas hacia otros servicios. Diagrama en ../ARQUITECTURA.md.
