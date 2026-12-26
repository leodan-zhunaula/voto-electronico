-- Esquema propuesto de db-urna (DRAFT, ADR-010). Sin fechas de voto, sin IP, sin autoincrementos.
CREATE TABLE credenciales_canjeadas (
  hash_token CHAR(64) PRIMARY KEY,
  proceso_id UUID NOT NULL,
  jrv_id VARCHAR(32) NOT NULL,
  huella_contenido CHAR(64)          -- HMAC-SHA256(token, papeletas canonicas); NULL tras el cierre
);
-- Opcion B: una fila por papeleta y, aparte, una fila por marca. No se relacionan entre si.
CREATE TABLE papeletas (
  id UUID PRIMARY KEY,               -- UUID v4 aleatorio
  proceso_id UUID NOT NULL,
  jrv_id VARCHAR(32) NOT NULL,
  papeleta_id VARCHAR(64) NOT NULL,
  clasificacion VARCHAR(8) NOT NULL CHECK (clasificacion IN ('VALIDO','BLANCO','NULO'))
);
CREATE TABLE votos (
  id UUID PRIMARY KEY,               -- UUID v4 aleatorio
  proceso_id UUID NOT NULL,
  jrv_id VARCHAR(32) NOT NULL,
  papeleta_id VARCHAR(64) NOT NULL,
  opcion_id VARCHAR(64) NOT NULL
);
CREATE TABLE jrv_cerradas (proceso_id UUID NOT NULL, jrv_id VARCHAR(32) NOT NULL, PRIMARY KEY (proceso_id, jrv_id));
-- Copia local de la clave publica y de las papeletas de cada mesa, fijada al abrirla.
CREATE TABLE mesas_config (
  proceso_id UUID NOT NULL,
  jrv_id VARCHAR(32) NOT NULL,
  kid VARCHAR(64) NOT NULL,
  clave_publica_pem TEXT NOT NULL,
  config_version INT NOT NULL,
  papeletas_json JSONB NOT NULL,
  PRIMARY KEY (proceso_id, jrv_id)
);
CREATE TABLE snapshots (
  snapshot_id VARCHAR(64) PRIMARY KEY, proceso_id UUID NOT NULL, jrv_id VARCHAR(32) NOT NULL,
  papeleta_id VARCHAR(64) NOT NULL, version INT NOT NULL, payload_json JSONB NOT NULL,
  hash CHAR(71) NOT NULL, generado_en TIMESTAMPTZ NOT NULL,
  UNIQUE (proceso_id, jrv_id, papeleta_id, version)
);

-- Snapshots y configuracion no se modifican (tampoco por el rol de la aplicacion).
CREATE FUNCTION rechazar_cambio() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  RAISE EXCEPTION 'tabla inmutable';
END $$;
CREATE TRIGGER snapshots_inmutables BEFORE UPDATE OR DELETE OR TRUNCATE ON snapshots
  FOR EACH STATEMENT EXECUTE FUNCTION rechazar_cambio();
CREATE TRIGGER mesas_config_inmutable BEFORE UPDATE OR DELETE OR TRUNCATE ON mesas_config
  FOR EACH STATEMENT EXECUTE FUNCTION rechazar_cambio();
-- Los permisos por rol (voto: SELECT, INSERT; cierre: ademas TRUNCATE) se definen al desplegar.
