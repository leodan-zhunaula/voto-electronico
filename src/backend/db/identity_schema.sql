-- Referencia de identity-jrv-service para firma y cierre (DRAFT, ADR-010, ADR-011, N8, N11).
-- Solo las tablas y columnas que intervienen en la concurrencia. Validar con Persona 2.
-- Transacciones READ COMMITTED. Orden de bloqueo en todas: jrv_estado -> habilitaciones.
-- La reescritura usa TRUNCATE, que no es MVCC: toda transaccion bloquea la tabla antes de leerla.
CREATE TABLE jrv_estado (
  proceso_id UUID NOT NULL,
  jrv_id VARCHAR(32) NOT NULL,
  estado VARCHAR(24) NOT NULL,
  cierre_en_curso BOOLEAN NOT NULL DEFAULT false,
  PRIMARY KEY (proceso_id, jrv_id)
);
CREATE TABLE habilitaciones (
  habilitacion_id UUID PRIMARY KEY,
  proceso_id UUID NOT NULL,
  jrv_id VARCHAR(32) NOT NULL,
  elector_ref VARCHAR(64) NOT NULL,
  estado VARCHAR(8) NOT NULL CHECK (estado IN ('EMITIDA','FIRMADA','VENCIDA')),
  codigo_hash CHAR(64),        -- HMAC-SHA256(secreto del servidor, codigo); NULL tras el cierre
  expira_en TIMESTAMPTZ,       -- NULL al firmar y al cerrar
  hash_mensaje CHAR(64),       -- N8: SHA-256 de los bytes del mensaje cegado; NULL tras el cierre
  UNIQUE (proceso_id, elector_ref)
);
-- Un codigo pertenece como maximo a una habilitacion de cualquier mesa, hasta el cierre de la suya.
CREATE UNIQUE INDEX habilitaciones_codigo ON habilitaciones (codigo_hash) WHERE codigo_hash IS NOT NULL;

-- Se llama en su PROPIA transaccion: saber la mesa antes de bloquearla evita un interbloqueo
-- con la reescritura del cierre.
CREATE FUNCTION mesa_de_codigo(p_codigo CHAR(64)) RETURNS TABLE (proceso UUID, jrv VARCHAR)
LANGUAGE plpgsql AS $$
BEGIN
  LOCK TABLE habilitaciones IN ACCESS SHARE MODE;
  RETURN QUERY SELECT h.proceso_id, h.jrv_id FROM habilitaciones h WHERE h.codigo_hash = p_codigo;
END $$;

-- EMITIDA | MESA_NO_DISPONIBLE | YA_HABILITADO | CODIGO_OCUPADO (generar otro y repetir)
CREATE FUNCTION habilitar(p_proceso UUID, p_jrv VARCHAR, p_elector VARCHAR, p_id UUID,
                          p_codigo CHAR(64), p_segundos INT) RETURNS TEXT LANGUAGE plpgsql AS $$
DECLARE filas INT;
BEGIN
  PERFORM 1 FROM jrv_estado WHERE proceso_id = p_proceso AND jrv_id = p_jrv
     AND estado = 'ABIERTA' AND NOT cierre_en_curso FOR SHARE;
  IF NOT FOUND THEN RETURN 'MESA_NO_DISPONIBLE'; END IF;
  LOCK TABLE habilitaciones IN ROW EXCLUSIVE MODE;
  INSERT INTO habilitaciones AS h
    VALUES (p_id, p_proceso, p_jrv, p_elector, 'EMITIDA', p_codigo,
            clock_timestamp() + make_interval(secs => p_segundos), NULL)
    ON CONFLICT (proceso_id, elector_ref) DO UPDATE
       SET estado = 'EMITIDA', codigo_hash = excluded.codigo_hash, expira_en = excluded.expira_en
     WHERE h.jrv_id = excluded.jrv_id AND h.estado <> 'FIRMADA'
       AND (h.estado = 'VENCIDA' OR h.expira_en IS NULL OR h.expira_en <= clock_timestamp());
  GET DIAGNOSTICS filas = ROW_COUNT;
  RETURN CASE WHEN filas = 1 THEN 'EMITIDA' ELSE 'YA_HABILITADO' END;
EXCEPTION WHEN unique_violation THEN
  RETURN 'CODIGO_OCUPADO';
END $$;

-- FIRMAR (primera emision) | REPETIDA (N8: volver a firmar) | OTRO_MENSAJE | NO_VIGENTE | MESA_CERRADA
-- El servicio firma dentro de la misma transaccion y entrega la firma solo despues del COMMIT.
CREATE FUNCTION reclamar_firma(p_proceso UUID, p_jrv VARCHAR, p_codigo CHAR(64), p_mensaje CHAR(64))
RETURNS TEXT LANGUAGE plpgsql AS $$
DECLARE mesa jrv_estado; h habilitaciones;
BEGIN
  IF p_codigo IS NULL OR p_mensaje IS NULL THEN RETURN 'NO_VIGENTE'; END IF;
  SELECT * INTO mesa FROM jrv_estado WHERE proceso_id = p_proceso AND jrv_id = p_jrv FOR SHARE;
  IF mesa.estado IS DISTINCT FROM 'ABIERTA' THEN RETURN 'MESA_CERRADA'; END IF;
  LOCK TABLE habilitaciones IN ROW EXCLUSIVE MODE;
  -- FOR UPDATE serializa a los firmantes de ESTA habilitacion: el segundo espera y ve FIRMADA.
  SELECT * INTO h FROM habilitaciones
    WHERE proceso_id = p_proceso AND jrv_id = p_jrv AND codigo_hash = p_codigo FOR UPDATE;
  IF h.habilitacion_id IS NULL THEN RETURN 'NO_VIGENTE'; END IF;
  IF h.estado = 'FIRMADA' THEN
    RETURN CASE WHEN h.hash_mensaje = p_mensaje THEN 'REPETIDA' ELSE 'OTRO_MENSAJE' END;
  END IF;
  -- Primera firma: solo EMITIDA, con plazo y sin vencer. Un NULL nunca autoriza.
  IF mesa.cierre_en_curso OR h.estado <> 'EMITIDA' OR h.expira_en IS NULL
     OR h.expira_en <= clock_timestamp() THEN
    RETURN 'NO_VIGENTE';
  END IF;
  UPDATE habilitaciones SET estado = 'FIRMADA', expira_en = NULL, hash_mensaje = p_mensaje
    WHERE habilitacion_id = h.habilitacion_id;
  RETURN 'FIRMAR';
END $$;

-- Transaccion 1 del cierre: EN_CURSO (tambien al repetir) | CODIGOS_VIGENTES | CERRADA | NO_ABIERTA
CREATE FUNCTION iniciar_cierre(p_proceso UUID, p_jrv VARCHAR) RETURNS TEXT LANGUAGE plpgsql AS $$
DECLARE mesa jrv_estado;
BEGIN
  SELECT * INTO mesa FROM jrv_estado WHERE proceso_id = p_proceso AND jrv_id = p_jrv FOR UPDATE;
  IF mesa.estado = 'SUFRAGIO_CERRADO' THEN RETURN 'CERRADA'; END IF;
  IF mesa.estado IS DISTINCT FROM 'ABIERTA' THEN RETURN 'NO_ABIERTA'; END IF;
  LOCK TABLE habilitaciones IN ACCESS SHARE MODE;
  IF EXISTS (SELECT 1 FROM habilitaciones WHERE proceso_id = p_proceso AND jrv_id = p_jrv
              AND estado = 'EMITIDA' AND expira_en > clock_timestamp()) THEN
    RETURN 'CODIGOS_VIGENTES';
  END IF;
  UPDATE jrv_estado SET cierre_en_curso = true WHERE proceso_id = p_proceso AND jrv_id = p_jrv;
  RETURN 'EN_CURSO';
END $$;

-- Transaccion 2, solo despues del 200/201 de ballot: CERRADA | SIN_INICIAR
CREATE FUNCTION declarar_cierre(p_proceso UUID, p_jrv VARCHAR) RETURNS TEXT LANGUAGE plpgsql AS $$
DECLARE mesa jrv_estado;
BEGIN
  SELECT * INTO mesa FROM jrv_estado WHERE proceso_id = p_proceso AND jrv_id = p_jrv FOR UPDATE;
  IF mesa.estado = 'SUFRAGIO_CERRADO' THEN RETURN 'CERRADA'; END IF;
  IF mesa.cierre_en_curso IS NOT TRUE THEN RETURN 'SIN_INICIAR'; END IF;
  LOCK TABLE habilitaciones IN ACCESS EXCLUSIVE MODE;
  UPDATE jrv_estado SET estado = 'SUFRAGIO_CERRADO' WHERE proceso_id = p_proceso AND jrv_id = p_jrv;
  CREATE TEMP TABLE tmp_habilitaciones ON COMMIT DROP AS SELECT * FROM habilitaciones;
  UPDATE tmp_habilitaciones
     SET estado = CASE estado WHEN 'FIRMADA' THEN 'FIRMADA' ELSE 'VENCIDA' END,
         codigo_hash = NULL, hash_mensaje = NULL, expira_en = NULL
   WHERE proceso_id = p_proceso AND jrv_id = p_jrv;
  TRUNCATE habilitaciones;
  INSERT INTO habilitaciones SELECT * FROM tmp_habilitaciones ORDER BY proceso_id, elector_ref;
  RETURN 'CERRADA';
END $$;
