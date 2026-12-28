"""Fabrica de la aplicacion Flask de cada servicio."""
import logging
import threading
import time
import uuid

from flask import Flask, Response, g, jsonify, request
from werkzeug.exceptions import HTTPException

from . import openapi
from .errores import ErrorApi, respuesta_error

registro = logging.getLogger("dawa.http")

# Rutas sin X-Request-Id, sin registros y sin metricas (API y AUDIT_CONTRACT, N26).
PREFIJOS_SENSIBLES = ("/api/v1/cabina", "/api/v1/urna")
LIMITE_CUERPO = 16 * 1024 * 1024  # archivos de hasta 15 MB mas el multipart


def es_sensible(ruta):
    return any(ruta == p or ruta.startswith(p + "/") for p in PREFIJOS_SENSIBLES)


class _Metricas:
    """Contadores en memoria, por proceso. Solo plantillas de ruta: nunca ids."""

    def __init__(self):
        self.datos, self.candado = {}, threading.Lock()

    def anotar(self, clave, segundos):
        with self.candado:
            n, total = self.datos.get(clave, (0, 0.0))
            self.datos[clave] = (n + 1, total + segundos)

    def texto(self, servicio):
        with self.candado:
            filas = sorted(self.datos.items())
        lineas = ["# TYPE http_peticiones_total counter",
                  "# TYPE http_duracion_segundos_total counter"]
        for (metodo, ruta, status), (n, total) in filas:
            etiquetas = f'servicio="{servicio}",metodo="{metodo}",ruta="{ruta}",status="{status}"'
            lineas.append(f"http_peticiones_total{{{etiquetas}}} {n}")
            lineas.append(f"http_duracion_segundos_total{{{etiquetas}}} {total:.6f}")
        return "\n".join(lineas) + "\n"


def _request_id():
    recibido = request.headers.get("X-Request-Id", "")
    try:
        if uuid.UUID(recibido).version == 4 and str(uuid.UUID(recibido)) == recibido.lower():
            return recibido.lower()
    except ValueError:
        pass
    return str(uuid.uuid4())


def crear_app(servicio, ruta_openapi=None, salud=None, sin_registro=()):
    """servicio: nombre para registros. salud(): False o excepcion -> 503 en /health.

    sin_registro: plantillas de ruta que tampoco se registran ni se miden.
    Las rutas del contrato van en un blueprint con url_prefix="/api/v1".
    """
    app = Flask(servicio)
    app.config["MAX_CONTENT_LENGTH"] = LIMITE_CUERPO
    app.json.ensure_ascii = False
    app.json.sort_keys = False
    metricas = _Metricas()
    omitidas = set(sin_registro) | {"/health", "/metrics"}

    @app.before_request
    def preparar():
        g.inicio = time.perf_counter()
        g.request_id = None if es_sensible(request.path) else _request_id()

    @app.after_request
    def cerrar(r):
        r.headers.setdefault("Cache-Control", "no-store")
        r.headers.setdefault("X-Content-Type-Options", "nosniff")
        if es_sensible(request.path):
            return r
        if g.get("request_id"):
            r.headers["X-Request-Id"] = g.request_id
        ruta = request.url_rule.rule if request.url_rule else "sin_ruta"
        if ruta not in omitidas:
            segundos = time.perf_counter() - g.get("inicio", time.perf_counter())
            metricas.anotar((request.method, ruta, r.status_code), segundos)
            registro.info("%s %s %s %.0fms request_id=%s", request.method, ruta,
                          r.status_code, segundos * 1000, g.get("request_id"))
        return r

    @app.errorhandler(ErrorApi)
    def de_la_api(e):
        return respuesta_error(e)

    @app.errorhandler(HTTPException)
    def de_flask(e):
        if e.code < 400:  # redirecciones internas
            return e
        cabeceras = {k: v for k, v in e.get_headers() if k == "Allow"}
        return respuesta_error(ErrorApi(e.code, cabeceras=cabeceras))

    @app.errorhandler(Exception)
    def inesperado(e):
        # Solo el tipo: el mensaje o la traza pueden llevar tokens o datos.
        if not es_sensible(request.path):
            registro.error("error interno %s request_id=%s", type(e).__name__,
                           g.get("request_id"))
        return respuesta_error(ErrorApi(500))

    @app.get("/health")
    def health():
        try:
            activo = salud is None or salud() is not False
        except Exception:
            activo = False
        if not activo:
            raise ErrorApi(503)
        return jsonify(estado="ACTIVO")

    @app.get("/metrics")
    def metrics():
        return Response(metricas.texto(servicio), mimetype="text/plain")

    if ruta_openapi:
        documento = openapi.cargar(ruta_openapi)  # falla al arrancar, no en la primera visita

        @app.get("/openapi.json")
        def openapi_json():
            return jsonify(documento)

        @app.get("/docs")
        def docs():
            return Response(openapi.PAGINA_DOCS.format(nombre=servicio), mimetype="text/html")

    return app
