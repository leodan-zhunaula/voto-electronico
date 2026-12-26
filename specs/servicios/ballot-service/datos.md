# Datos de ballot-service (DRAFT)

- **v1.6:** ver src/backend/db/urna_schema.sql
- **Ajustes propuestos:** Se elimina idempotency_keys; nuevas jrv_cerradas, papeletas, mesas_config y columna huella_contenido (ADR-010). `ballot` carga `mesas_config` al recibir `urna-vacia`, desde `electoral` (papeletas) e `identity` (clave pública); una sola vez por mesa

Sin claves foráneas hacia otros servicios. Diagrama en ../ARQUITECTURA.md.
