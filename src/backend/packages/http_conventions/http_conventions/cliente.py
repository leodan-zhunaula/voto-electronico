"""Llamadas entre servicios: tiempos limite y 503 si la dependencia falla."""
import requests
from flask import g, has_request_context

from .errores import ErrorApi


class Cliente:
    """base: URL del servicio sin /api/v1 (p. ej. ELECTORAL_URL).

    token(): devuelve el JWT de servicio (lo dara auth_middleware). Los 4xx se
    devuelven al que llama; conexion, tiempo agotado y 5xx son 503. Sin reintentos.
    """

    def __init__(self, base, token=None, tiempo=(3, 10), sesion=None):
        self.base = base.rstrip("/") + "/api/v1"
        self.token, self.tiempo = token, tiempo
        self.sesion = sesion or requests.Session()
        self.sesion.trust_env = False  # nunca por un proxy del entorno

    def pedir(self, metodo, ruta, **kwargs):
        if not ruta.startswith("/"):
            raise ValueError("la ruta empieza por /")
        cabeceras = dict(kwargs.pop("headers", {}))
        if self.token:
            cabeceras["Authorization"] = f"Bearer {self.token()}"
        if has_request_context() and g.get("request_id"):
            cabeceras["X-Request-Id"] = g.request_id
        try:
            r = self.sesion.request(metodo, self.base + ruta, headers=cabeceras,
                                    timeout=self.tiempo, allow_redirects=False, **kwargs)
        except requests.RequestException:
            raise ErrorApi(503) from None
        if r.status_code >= 500:
            raise ErrorApi(503)
        return r

    def get(self, ruta, **kwargs):
        return self.pedir("GET", ruta, **kwargs)

    def post(self, ruta, **kwargs):
        return self.pedir("POST", ruta, **kwargs)
