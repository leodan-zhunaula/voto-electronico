"""Token propio del servicio (D6, I23): se reutiliza hasta vencer."""
import os
import threading
import time

from http_conventions import Cliente, ErrorApi

MARGEN = 60
ESPERA_TRAS_FALLO = 5


class TokenServicio:
    """Uso: Cliente(url, token=TokenServicio.desde_entorno("acta-service"))."""

    def __init__(self, nombre, secreto, identidad, reloj=time.monotonic):
        self.nombre, self._secreto, self.identidad, self.reloj = nombre, secreto, identidad, reloj
        # (token, vence) se cambia de una vez: se lee sin candado.
        self._estado, self._reintento = (None, 0.0), 0.0
        self._candado = threading.Lock()

    @classmethod
    def desde_entorno(cls, nombre):
        """IDENTITY_URL y SERVICE_SECRET."""
        return cls(nombre, os.environ["SERVICE_SECRET"], Cliente(os.environ["IDENTITY_URL"]))

    def __call__(self):
        (token, vence), ahora = self._estado, self.reloj()
        if token and ahora < vence - MARGEN:
            return token
        vigente = bool(token) and ahora < vence
        # Solo un hilo renueva: con un token vigente, los demas no hacen cola.
        if not self._candado.acquire(blocking=not vigente):
            return token
        try:
            return self._renovar()
        finally:
            self._candado.release()

    def _renovar(self):
        (anterior, vence), ahora = self._estado, self.reloj()
        if anterior and ahora < vence - MARGEN:
            return anterior
        try:
            if ahora < self._reintento:
                raise ErrorApi(503)
            r = self.identidad.post("/auth/servicio",
                                    json={"servicio": self.nombre, "secreto": self._secreto})
            if r.status_code != 200:
                raise ErrorApi(503)
            cuerpo = r.json()
            token, dura = cuerpo["access_token"], float(cuerpo["expira_en"])
            if not isinstance(token, str) or not token:
                raise ErrorApi(503)
        except (ErrorApi, KeyError, TypeError, ValueError):
            if ahora >= self._reintento:  # hubo intento real; el plazo cuenta desde el fallo
                self._reintento = self.reloj() + ESPERA_TRAS_FALLO
            # Con identity caido se conserva el token mientras siga vigente.
            if anterior and self.reloj() < vence:
                return anterior
            raise ErrorApi(503) from None
        self._estado = (token, ahora + dura)
        return token
