-- Esquema propuesto de db-urna (DRAFT). Sin fechas, sin IP, sin autoincrementos.
CREATE TABLE credenciales_canjeadas (
  hash_token CHAR(64) PRIMARY KEY,
  proceso_id UUID NOT NULL,
  jrv_id VARCHAR(32) NOT NULL,
  huella_contenido CHAR(64)          -- HMAC-SHA256(token, papeletas canonicas); NULL tras el cierre
);
CREATE TABLE votos (
  id UUID PRIMARY KEY,               -- UUID v4 aleatorio
  proceso_id UUID NOT NULL,
  jrv_id VARCHAR(32) NOT NULL,
  papeleta_id VARCHAR(64) NOT NULL,
  clasificacion VARCHAR(8) NOT NULL CHECK (clasificacion IN ('VALIDO','BLANCO','NULO')),
  opcion_id VARCHAR(64),
  CHECK ((clasificacion = 'VALIDO') = (opcion_id IS NOT NULL))
);
CREATE TABLE jrv_cerradas (proceso_id UUID NOT NULL, jrv_id VARCHAR(32) NOT NULL, PRIMARY KEY (proceso_id, jrv_id));
CREATE TABLE snapshots (
  snapshot_id VARCHAR(64) PRIMARY KEY, proceso_id UUID NOT NULL, jrv_id VARCHAR(32) NOT NULL,
  papeleta_id VARCHAR(64) NOT NULL, version INT NOT NULL, payload_json JSONB NOT NULL,
  hash CHAR(71) NOT NULL, generado_en TIMESTAMPTZ NOT NULL,
  UNIQUE (proceso_id, jrv_id, papeleta_id, version)
);
