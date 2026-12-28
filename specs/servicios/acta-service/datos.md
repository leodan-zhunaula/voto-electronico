# Datos de acta-service (DRAFT)

- **v1.6:** plantillas_acta, actas, acta_archivos, registro_firmantes
- **Ajustes propuestos:** plantillas por proceso_id; actas con tipo, folio, observaciones; firmantes por miembro_ref; actas guarda snapshot_hash; nuevas idempotency_keys, auditoria

Sin claves foráneas hacia otros servicios. Diagrama en ../ARQUITECTURA.md.

## Columnas de partida (guía v1.7)
Borrador: su dueño lo ajusta. Si difiere de las decisiones, la ficha o los schemas, mandan estos.

```
plantillas_acta(id UUID PK, papeleta_id, version INT, config_json JSONB, estado)
actas(acta_id PK, snapshot_id, proceso_id UUID, jrv_id, papeleta_id, version INT, pdf_path, layout_json_path, estado)
acta_archivos(archivo_id PK, acta_id FK, version INT, copia, pagina INT, storage_path, hash_sha256, mime_real, tamano_bytes INT, cargado_por_sub, cargado_en)
registro_firmantes(id UUID PK, acta_id FK, rol, estado FIRMA|NO_FIRMA|AUSENTE, observacion, verificado_por_sub)
```
