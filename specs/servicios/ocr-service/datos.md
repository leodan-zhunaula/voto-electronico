# Datos de ocr-service (DRAFT)

- **v1.6:** lecturas
- **Ajustes propuestos:** Único (archivo_id, archivo_version, modelo_version) salvo relectura forzada: añadir `intento`; idempotency_keys

Sin claves foráneas hacia otros servicios. Diagrama en ../ARQUITECTURA.md.

## Columnas de partida (guía v1.7)
Borrador: su dueño lo ajusta. Si difiere de las decisiones, la ficha o los schemas, mandan estos.

```
lecturas(lectura_id PK, acta_id, archivo_id, archivo_version INT, estado EN_COLA|PROCESANDO|COMPLETADA|FALLIDA, modelo_nombre, modelo_version, parametros_json JSONB, resultado_json JSONB, error_msg, creado_en)
```
