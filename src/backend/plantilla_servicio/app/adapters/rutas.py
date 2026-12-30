"""Rutas de ejemplo: sustitúyelas por las de tu openapi.yaml."""
from urllib.parse import quote

from flask import Blueprint, g, jsonify

from auth_middleware import publico, requiere
from http_conventions import ErrorApi


def crear_api(electoral):
    api = Blueprint("api", __name__)

    @api.get("/ejemplo/publico")
    @publico
    def abierta():
        return jsonify(mensaje="ruta pública")

    # roles y servicios: los x-roles y x-servicios de tu ruta.
    # proceso_en="id": quien tenga ámbito de proceso solo entra al suyo.
    @api.get("/procesos/<id>/ejemplo")
    @requiere(["ADMIN_ELECTORAL", "AUDITOR"], proceso_en="id")
    def protegida(id):
        if id in (".", ".."):
            raise ErrorApi(404)
        # Llamada a otro servicio con el token propio (no se reenvía el del usuario).
        r = electoral.get(f"/procesos/{quote(id, safe='')}")
        if r.status_code == 404:
            raise ErrorApi(404)
        if r.status_code != 200:
            raise ErrorApi(503)
        return jsonify(actor=g.actor, rol=g.rol, proceso=r.json())

    return api
