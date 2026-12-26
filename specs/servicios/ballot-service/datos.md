# Datos de ballot-service (DRAFT)

- **v1.6:** ver src/backend/db/urna_schema.sql
- **Ajustes propuestos:** Se elimina idempotency_keys; nuevas jrv_cerradas, papeletas, mesas_config y columna huella_contenido (ADR-010). Pendiente: definir quién carga mesas_config

Sin claves foráneas hacia otros servicios. Diagrama en ../ARQUITECTURA.md.
