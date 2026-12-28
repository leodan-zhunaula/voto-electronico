# Datos de identity-jrv-service (DRAFT)

- **v1.6:** usuarios, padron_electores, jrv_estado PK(proceso_id, jrv_id) con `recinto_id` (N27; el SQL de referencia aún no lo tiene), habilitaciones (`expira_en` NULL, `hash_mensaje` hasta el cierre), incidentes, auditoria_operativa
- **Ajustes propuestos:** Nuevas: miembros_jrv, coordinadores, claves_firma(proceso_id, jrv_id, kid, ruta de clave), servicios(nombre, secreto_hash), idempotency_keys

Sin claves foráneas hacia otros servicios. Diagrama en ../ARQUITECTURA.md.
- **`participo` (constancia):** `true` si la habilitación está `FIRMADA`. Significa asistencia y participación, sin mirar el contenido. Una credencial firmada y no canjeada se reporta como `DESCUADRE_PARTICIPACION`.
- **Orden de firmas (ADR-010, decidido):** al cerrar el sufragio se reescribe `habilitaciones` en una transacción, ordenada por `elector_ref` y con el método de `urna_cierre.sql`. No se guarda la hora de firma, ni en la tabla, ni en auditoría, ni en logs.
- **Cierre (ADR-011, decidido por P8; faltan revisiones):** `jrv_estado.cierre_en_curso`. Habilitaciones y firmas leen la fila de la mesa con `FOR SHARE`; el cierre la toma con `FOR UPDATE`.
- **Una firma por habilitación:** `FOR SHARE` de la mesa no excluye a dos firmantes. Quien firma bloquea además **su** habilitación (`FOR UPDATE`), firma dentro de la transacción y entrega la respuesta solo tras el `COMMIT`. El segundo espera y ve `FIRMADA`: mismo mensaje, misma firma (N8); otro, `409`.
- **N8:** `hash_mensaje` es el SHA-256 de los **bytes** del mensaje cegado (no del texto base64).
- **Orden de bloqueo:** `jrv_estado` y después `habilitaciones`. La reescritura usa `TRUNCATE`, así que toda transacción bloquea la tabla antes de leerla. La mesa de un código se busca en una transacción aparte, antes: hacerlo en la misma puede interbloquear con el cierre.
- Referencia ejecutable: `src/backend/db/identity_schema.sql`.

## Columnas de partida (guía v1.7)
Borrador: su dueño lo ajusta. Si difiere de las decisiones, la ficha o los schemas, mandan estos.

```
usuarios(id UUID PK, username UNIQUE, password_hash, rol, estado)
padron_electores(id UUID PK, proceso_id UUID, elector_ref, nombre_ficticio, jrv_id, estado_participacion, UNIQUE(proceso_id, elector_ref))
incidentes(id UUID PK, proceso_id UUID, jrv_id, tipo, detalle, registrado_por_sub, creado_en)
auditoria_operativa(id UUID PK, actor_sub, accion, entidad, detalle_json, creado_en)  -- nunca habilitaciones ni firmas
```
