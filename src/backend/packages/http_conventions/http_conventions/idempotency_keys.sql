-- Tabla de Idempotency-Key. Cada servicio que use @idempotente la crea en SU base.
CREATE TABLE idempotency_keys (
  ruta VARCHAR(200) NOT NULL,
  actor VARCHAR(128) NOT NULL,
  clave UUID NOT NULL,
  huella CHAR(64) NOT NULL,
  reserva UUID NOT NULL,
  status SMALLINT,              -- NULL mientras la peticion esta en curso
  tipo VARCHAR(100),
  cuerpo BYTEA,
  creado_en TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (ruta, actor, clave)
);
