"""Idempotency-Key (IDEMPOTENCY_CONTRACT.md). La unicidad de dominio sigue siendo la garantia."""
import functools
import hashlib
import json
import uuid

from flask import Response, current_app, g, request

from .errores import ErrorApi, respuesta_error

# Excepciones del contrato: aqui guardar la respuesta romperia la privacidad.
PROHIBIDAS = ("/api/v1/auth", "/api/v1/cabina", "/api/v1/urna", "/habilitaciones",
              "/snapshots", "/api/v1/eventos")


class AlmacenPostgres:
    """conectar() entrega una conexion psycopg nueva a la base propia del servicio.

    La reserva se confirma aparte de la transaccion del dominio: asi una
    peticion simultanea la ve y recibe 409.
    """

    def __init__(self, conectar, abandono_segundos=300):
        self.conectar, self.abandono = conectar, abandono_segundos

    def reservar(self, ambito, huella, reserva):
        """None si la reserva es nuestra; si no, (huella, status, tipo, cuerpo)."""
        with self.conectar() as c:
            # Caduca a las 24 h; una reserva sin respuesta se da por abandonada antes.
            c.execute(
                "DELETE FROM idempotency_keys WHERE ruta=%s AND actor=%s AND clave=%s AND "
                "(creado_en < now() - interval '24 hours' OR (status IS NULL AND "
                "creado_en < now() - make_interval(secs => %s)))", (*ambito, self.abandono))
            nueva = c.execute(
                "INSERT INTO idempotency_keys (ruta, actor, clave, huella, reserva) "
                "VALUES (%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING RETURNING 1",
                (*ambito, huella, reserva)).fetchone()
            if nueva:
                return None
            fila = c.execute(
                "SELECT huella, status, tipo, cuerpo FROM idempotency_keys "
                "WHERE ruta=%s AND actor=%s AND clave=%s", ambito).fetchone()
        # Si otra la libero entre ambas sentencias, se trata como en curso.
        return fila or (huella, None, None, None)

    def guardar(self, ambito, reserva, status, tipo, cuerpo):
        with self.conectar() as c:
            c.execute("UPDATE idempotency_keys SET status=%s, tipo=%s, cuerpo=%s "
                      "WHERE ruta=%s AND actor=%s AND clave=%s AND reserva=%s",
                      (status, tipo, cuerpo, *ambito, reserva))

    def liberar(self, ambito, reserva):
        with self.conectar() as c:
            c.execute("DELETE FROM idempotency_keys WHERE ruta=%s AND actor=%s AND clave=%s "
                      "AND reserva=%s", (*ambito, reserva))


def _huella():
    """Del contenido, no de los bytes del multipart (su separador cambia en cada envio)."""
    h = hashlib.sha256()

    def agregar(*partes):
        for p in partes:
            p = p if isinstance(p, bytes) else p.encode()
            h.update(len(p).to_bytes(8, "big") + p)

    agregar(request.method, request.path, json.dumps(sorted(request.args.items(multi=True))))
    if request.mimetype == "multipart/form-data":
        for nombre, valor in sorted(request.form.items(multi=True)):
            agregar(nombre, valor)
        for nombre, archivo in sorted(request.files.items(multi=True),
                                      key=lambda x: (x[0], x[1].filename or "")):
            agregar(nombre, archivo.filename or "", archivo.stream.read())
            archivo.stream.seek(0)
    elif request.is_json and (dato := request.get_json(silent=True)) is not None:
        agregar(json.dumps(dato, sort_keys=True, separators=(",", ":")))
    else:
        agregar(request.get_data())
    return h.hexdigest()


def idempotente(almacen):
    """Decorador. Va debajo del de autenticacion, que debe fijar g.actor (sub o svc:)."""

    def decorar(vista):
        @functools.wraps(vista)
        def envuelta(*args, **kwargs):
            regla = request.url_rule.rule
            if any(p in regla for p in PROHIBIDAS):
                raise RuntimeError(f"{regla} no admite Idempotency-Key (contrato)")
            if not g.get("actor"):
                raise RuntimeError("@idempotente necesita g.actor")
            texto = request.headers.get("Idempotency-Key", "")
            try:
                clave = str(uuid.UUID(texto))
            except ValueError:
                raise ErrorApi(400, detalles=[{"campo": "Idempotency-Key",
                                               "motivo": "UUID obligatorio"}]) from None
            ambito = (f"{request.method} {regla}", g.actor, clave)
            huella, reserva = _huella(), str(uuid.uuid4())
            previa = almacen.reservar(ambito, huella, reserva)
            if previa:
                otra_huella, status, tipo, cuerpo = previa
                if otra_huella != huella:
                    raise ErrorApi(409, "IDEMPOTENCIA_EN_CONFLICTO",
                                   "La clave ya se usó con otro contenido")
                if status is None:
                    raise ErrorApi(409, "IDEMPOTENCIA_EN_CONFLICTO",
                                   "La petición con esta clave sigue en curso")
                return Response(bytes(cuerpo), status=status, content_type=tipo)
            guardada = False
            try:
                try:
                    respuesta = current_app.make_response(vista(*args, **kwargs))
                except ErrorApi as e:
                    respuesta = respuesta_error(e)
                # 5xx y 429 no se guardan: repetir vuelve a ejecutar.
                if respuesta.status_code < 500 and respuesta.status_code != 429:
                    almacen.guardar(ambito, reserva, respuesta.status_code,
                                    respuesta.content_type, respuesta.get_data())
                    guardada = True
                return respuesta
            finally:
                if not guardada:
                    almacen.liberar(ambito, reserva)

        return envuelta

    return decorar
