# Datos de results-service (DRAFT)

- **v1.6:** eventos_procesados (+`payload_hash`), resultados_jrv (+`modalidad`, `validos`, `marcas_validas`), resultados_opcion, sync_state
- **Ajustes propuestos:** Sin cambios adicionales

Sin claves foráneas hacia otros servicios. Diagrama en ../ARQUITECTURA.md.

## Columnas de partida (guía v1.7)
Borrador: su dueño lo ajusta. Si difiere de las decisiones, la ficha o los schemas, mandan estos.

```
eventos_procesados(id UUID PK, proceso_id UUID, jrv_id, version INT, evento_id UNIQUE, payload_hash, procesado_en, UNIQUE(proceso_id, jrv_id, version))
resultados_jrv(id UUID PK, proceso_id UUID, jrv_id, papeleta_id, modalidad, provincia, canton, parroquia, exterior BOOL, sufragantes INT, validos INT, marcas_validas INT, blancos INT, nulos INT, total INT, snapshot_hash, publicada_en)
resultados_opcion(id UUID PK, resultado_jrv_id FK, opcion_id, etiqueta, votos INT)
sync_state(id INT PK, ultima_secuencia BIGINT, ultimo_sync_en)
```
