-- Cierre de una mesa en db-urna (D2 + D3, ADR-010). DRAFT: validar con Persona 3.
-- Parametros psql: :proceso_id y :jrv_id
-- Reescribe las TRES tablas en UNA transaccion: elimina la correlacion por xmin/ctid
-- y borra huella_contenido de la mesa que cierra. El LOCK evita perder votos de otras mesas.
-- TRUNCATE conserva permisos, dueno y nombres de indices. Requiere READ COMMITTED.
-- El COMMIT de este script es el cierre efectivo de la mesa (ADR-011). Si algo falla, no cambia nada.
-- Ejecutar con ON_ERROR_STOP.
BEGIN ISOLATION LEVEL READ COMMITTED;
LOCK TABLE credenciales_canjeadas, papeletas, votos IN ACCESS EXCLUSIVE MODE;

INSERT INTO jrv_cerradas (proceso_id, jrv_id) VALUES (:'proceso_id', :'jrv_id') ON CONFLICT DO NOTHING;

CREATE TEMP TABLE tmp_credenciales ON COMMIT DROP AS SELECT * FROM credenciales_canjeadas;
UPDATE tmp_credenciales SET huella_contenido = NULL
 WHERE proceso_id = :'proceso_id' AND jrv_id = :'jrv_id';
CREATE TEMP TABLE tmp_papeletas ON COMMIT DROP AS SELECT * FROM papeletas;
CREATE TEMP TABLE tmp_votos ON COMMIT DROP AS SELECT * FROM votos;

TRUNCATE credenciales_canjeadas, papeletas, votos;
INSERT INTO credenciales_canjeadas SELECT * FROM tmp_credenciales ORDER BY hash_token;
INSERT INTO papeletas SELECT * FROM tmp_papeletas ORDER BY id;
INSERT INTO votos SELECT * FROM tmp_votos ORDER BY id;
COMMIT;
