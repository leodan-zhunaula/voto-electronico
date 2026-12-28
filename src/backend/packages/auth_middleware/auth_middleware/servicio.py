"""Token propio del servicio (D6, I23): se reutiliza hasta vencer."""
import os
import threading
import time

from http_conventions import Cliente, ErrorApi

MARGEN = 60


class TokenServicio:
    """Uso: Cliente(url, token=TokenServicio.desde_entorno("acta-service"))."""

    def __init__(self, nombre, secreto, identidad, reloj=time.monotonic):
        self.nombre, self._secreto, self.identidad, self.reloj = nombre, secreto, identidad, reloj
        self._token, self._vence = None, 0.0
        self._candado = threading.Lock()

    @classmethod
    def desde_entorno(cls, nombre):
        """IDENTITY_URL y SERVICE_SECRET."""
        return cls(nombre, os.environ["SERVICE_SECRET"], Cliente(os.environ["IDENTITY_URL"]))

    def __call__(self):
        with self._candado:
            ahora = self.reloj()
            if self._token and ahora < self._vence - MARGEN:
                return self._token
            try:
                r = self.identidad.post("/auth/servicio",
                                        json={"servicio": self.nombre, "secreto": self._secreto})
                if r.status_code != 200:
                    raise ErrorApi(503)
                cuerpo = r.json()
                token, dura = str(cuerpo["access_token"]), float(cuerpo["expira_en"])
            except (ErrorApi, KeyError, TypeError, ValueError):
                # Con identity caido se conserva el token mientras siga vigente.
                if self._token and ahora < self._vence:
                    return self._token
                raise ErrorApi(503) from None
            self._token, self._vence = token, ahora + dura
            return token
