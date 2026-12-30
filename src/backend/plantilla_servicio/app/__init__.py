"""Plantilla de servicio: cópiala a services/<tu-servicio>/ y cambia NOMBRE y las rutas."""
from auth_middleware import TokenServicio, Verificador, proteger
from http_conventions import Cliente, crear_app

from .adapters.rutas import crear_api

NOMBRE = "plantilla-service"  # tu nombre tal como sale en x-servicios, p. ej. "acta-service"


def crear(verificador=None, electoral=None):
    """Las pruebas pasan sus dobles; en ejecución todo sale del entorno (si falta, no arranca)."""
    import os

    app = crear_app(NOMBRE)
    proteger(app, verificador or Verificador.desde_entorno())
    if electoral is None:
        electoral = Cliente(os.environ["ELECTORAL_URL"], token=TokenServicio.desde_entorno(NOMBRE))
    app.register_blueprint(crear_api(electoral), url_prefix="/api/v1")
    return app
