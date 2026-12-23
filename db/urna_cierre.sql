-- Cierre de una mesa en db-urna (D2 + D3). DRAFT: validar con Persona 3.
-- Parametros psql: :proceso_id y :jrv_id
-- Reescribe AMBAS tablas en UNA transaccion: elimina la correlacion por xmin/ctid
-- y borra huella_contenido de la mesa que cierra. El LOCK evita perder votos de otras mesas.
BEGIN;
LOCK TABLE credenciales_canjeadas, votos IN ACCESS EXCLUSIVE MODE;

INSERT INTO jrv_cerradas (proceso_id, jrv_id) VALUES (:'proceso_id', :'jrv_id') ON CONFLICT DO NOTHING;

CREATE TABLE credenciales_nueva (LIKE credenciales_canjeadas INCLUDING ALL);
INSERT INTO credenciales_nueva (hash_token, proceso_id, jrv_id, huella_contenido)
  SELECT hash_token, proceso_id, jrv_id,
         CASE WHEN proceso_id = :'proceso_id' AND jrv_id = :'jrv_id' THEN NULL ELSE huella_contenido END
  FROM credenciales_canjeadas ORDER BY hash_token;
DROP TABLE credenciales_canjeadas;
ALTER TABLE credenciales_nueva RENAME TO credenciales_canjeadas;

CREATE TABLE votos_nueva (LIKE votos INCLUDING ALL);
INSERT INTO votos_nueva SELECT * FROM votos ORDER BY id;
DROP TABLE votos;
ALTER TABLE votos_nueva RENAME TO votos;
COMMIT;
