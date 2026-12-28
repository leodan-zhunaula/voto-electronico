# Datos de reconciliation-service (DRAFT)

- **v1.6:** conciliaciones, revisiones, outbox_events
- **Ajustes propuestos:** conciliaciones guarda proceso_id y jrv_id; nuevas correcciones y verificaciones_firma; nuevas cierres_jrv UNIQUE(proceso_id, jrv_id), idempotency_keys, auditoria

Sin claves foráneas hacia otros servicios. Diagrama en ../ARQUITECTURA.md.

## Columnas de partida (guía v1.7)
Borrador: su dueño lo ajusta. Si difiere de las decisiones, la ficha o los schemas, mandan estos.

```
conciliaciones(id UUID PK, proceso_id UUID, jrv_id, acta_id, snapshot_id, lectura_id, estado OBSERVADA|PENDIENTE_VERIFICACION|CONCILIADA, diferencias_json JSONB, creado_en)
revisiones(id UUID PK, conciliacion_id FK, causa, estado, operador_sub, revisor_sub CHECK (revisor_sub <> operador_sub), resolucion, evidencia_ref, resuelto_en)
outbox_events(evento_id PK, secuencia BIGINT UNIQUE, tipo, payload_json JSONB, estado, intentos INT, proximo_intento_en)
```
