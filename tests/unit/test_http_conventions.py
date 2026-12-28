import io
import json
import logging
import pathlib
import uuid

import pytest
import requests
import yaml
from flask import Blueprint, g, jsonify, request
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

from http_conventions import (Cliente, ErrorApi, crear_app, idempotente, paginar,
                              parametros_pagina)
from http_conventions.openapi import cargar

RAIZ = pathlib.Path(__file__).resolve().parents[2]
SERVICIOS = sorted((RAIZ / "specs" / "servicios").glob("*/openapi.yaml"))
ESQUEMAS = RAIZ / "specs" / "contracts" / "schemas"


def _validar_error(r):
    docs = [json.loads((ESQUEMAS / n).read_text()) for n in ("common.schema.json", "error.schema.json")]
    reg = Registry().with_resources((d["$id"], Resource.from_contents(d)) for d in docs)
    Draft202012Validator(docs[1], registry=reg).validate(r.get_json())
    return r.get_json()["error"]


class Memoria:
    def __init__(self):
        self.filas = {}

    def reservar(self, ambito, huella, reserva):
        if ambito in self.filas:
            return tuple(self.filas[ambito][:4])
        self.filas[ambito] = [huella, None, None, None, reserva]

    def guardar(self, ambito, reserva, status, tipo, cuerpo):
        self.filas[ambito][1:4] = [status, tipo, cuerpo]

    def liberar(self, ambito, reserva):
        self.filas.pop(ambito, None)


@pytest.fixture
def entorno():
    app = crear_app("prueba")
    api = Blueprint("api", __name__)
    almacen, hechas = Memoria(), []

    @api.get("/jrv/<jrv_id>")
    def mesa(jrv_id):
        return jsonify(jrv_id=jrv_id)

    @api.get("/lista")
    def lista():
        _, size, offset = parametros_pagina()
        datos = list(range(30))
        return jsonify(paginar(datos[offset:offset + size], len(datos)))

    @api.route("/urna/sufragios", methods=["POST"])
    @api.route("/cabina/firmas", methods=["POST"])
    def sensible():
        if request.args.get("falla"):
            raise RuntimeError("token=SECRETO")
        raise ErrorApi(409, "CREDENCIAL_CANJEADA")

    @api.get("/falla")
    def falla():
        raise RuntimeError("clave=SECRETO")

    @api.post("/cosas")
    @idempotente(almacen)
    def crear():
        hechas.append(1)
        if request.args.get("status"):
            raise ErrorApi(int(request.args["status"]))
        archivo = request.files.get("archivo")
        return jsonify(n=len(hechas), leido=archivo.read().decode() if archivo else None), 201

    @api.post("/jrv/<jrv_id>/habilitaciones")
    @idempotente(almacen)
    def habilitar(jrv_id):
        hechas.append(1)
        return jsonify({}), 201

    @app.before_request
    def actor():
        g.actor = request.headers.get("X-Actor", "usr_1")

    app.register_blueprint(api, url_prefix="/api/v1")
    return app.test_client(), almacen, hechas


@pytest.mark.parametrize("metodo,ruta,status", [("get", "/nada", 404), ("delete", "/api/v1/lista", 405),
                                                ("get", "/api/v1/falla", 500)])
def test_todo_error_usa_el_envelope(entorno, metodo, ruta, status):
    r = getattr(entorno[0], metodo)(ruta)
    assert r.status_code == status
    error = _validar_error(r)
    assert error["request_id"] == r.headers["X-Request-Id"]
    assert "SECRETO" not in r.get_data(as_text=True)


def test_un_error_interno_no_registra_el_mensaje(entorno, caplog):
    caplog.set_level(logging.DEBUG)
    entorno[0].get("/api/v1/falla?token=SECRETO")
    assert "RuntimeError" in caplog.text and "SECRETO" not in caplog.text


def test_request_id_valido_se_conserva_y_otro_se_reemplaza(entorno):
    propio = str(uuid.uuid4())
    assert entorno[0].get("/api/v1/lista", headers={"X-Request-Id": propio}).headers["X-Request-Id"] == propio
    assert entorno[0].get("/api/v1/lista", headers={"X-Request-Id": "abc"}).headers["X-Request-Id"] != "abc"


@pytest.mark.parametrize("ruta", ["/api/v1/urna/sufragios", "/api/v1/cabina/firmas",
                                  "/api/v1/urna/sufragios?falla=1", "/api/v1/cabina/no-existe"])
def test_urna_y_cabina_no_dejan_rastro(entorno, caplog, ruta):
    caplog.set_level(logging.DEBUG)
    r = entorno[0].post(ruta, headers={"X-Request-Id": str(uuid.uuid4())})
    assert "X-Request-Id" not in r.headers
    assert _validar_error(r)["request_id"] is None
    assert not [x for x in caplog.records if x.name.startswith("dawa")]
    metricas = entorno[0].get("/metrics").get_data(as_text=True)
    assert "urna" not in metricas and "cabina" not in metricas and "sin_ruta" not in metricas


def test_metricas_y_registro_usan_la_plantilla_no_el_id(entorno, caplog):
    caplog.set_level(logging.INFO)
    entorno[0].get("/api/v1/jrv/JRV-777?q=hola")
    metricas = entorno[0].get("/metrics").get_data(as_text=True)
    assert 'ruta="/api/v1/jrv/<jrv_id>"' in metricas
    assert "JRV-777" not in metricas + caplog.text and "hola" not in caplog.text


def test_salud():
    assert crear_app("a").test_client().get("/health").status_code == 200
    r = crear_app("b", salud=lambda: 1 / 0).test_client().get("/health")
    assert r.status_code == 503 and _validar_error(r)["codigo"] == "DEPENDENCIA_NO_DISPONIBLE"


def test_paginacion(entorno):
    cuerpo = entorno[0].get("/api/v1/lista?page=2&size=10").get_json()
    assert cuerpo == {"items": list(range(10, 20)), "page": 2, "size": 10, "total": 30}


@pytest.mark.parametrize("query", ["page=0", "size=101", "page=-1", "size=abc", "page=%C2%B2",
                                   "page=" + "9" * 5000])
def test_paginacion_invalida(entorno, query):
    r = entorno[0].get(f"/api/v1/lista?{query}")
    assert r.status_code == 400 and _validar_error(r)["detalles"]


def _post(cliente, clave, ruta="/api/v1/cosas", **kw):
    cabeceras = {"Idempotency-Key": clave, **kw.pop("headers", {})}
    return cliente.post(ruta, headers=cabeceras, **kw)


def test_repetir_devuelve_lo_mismo_sin_repetir_efectos(entorno):
    cliente, _, hechas = entorno
    clave = str(uuid.uuid4())
    a = _post(cliente, clave, json={"x": 1, "y": 2})
    b = _post(cliente, clave, data='{"y":2,  "x":1}', content_type="application/json")
    assert (a.status_code, a.data) == (b.status_code, b.data) and len(hechas) == 1
    c = _post(cliente, clave, json={"x": 2})
    assert c.status_code == 409 and _validar_error(c)["codigo"] == "IDEMPOTENCIA_EN_CONFLICTO"
    assert _post(cliente, clave, json={"x": 1}, headers={"X-Actor": "usr_2"}).status_code == 201


def test_multipart_no_depende_del_separador(entorno):
    cliente, _, hechas = entorno
    clave = str(uuid.uuid4())

    def subir(texto):
        return _post(cliente, clave, data={"archivo": (io.BytesIO(texto), "a.pdf")},
                     content_type="multipart/form-data")

    assert subir(b"uno").get_json()["leido"] == "uno"  # la vista aun puede leer el archivo
    assert subir(b"uno").status_code == 201 and len(hechas) == 1
    assert subir(b"dos").status_code == 409


@pytest.mark.parametrize("status,ejecuciones", [(500, 2), (503, 2), (429, 2), (409, 1), (422, 1)])
def test_que_respuestas_se_guardan(entorno, status, ejecuciones):
    cliente, _, hechas = entorno
    clave = str(uuid.uuid4())
    for _ in range(2):
        assert _post(cliente, clave, f"/api/v1/cosas?status={status}").status_code == status
    assert len(hechas) == ejecuciones


def test_en_curso_sin_clave_y_rutas_prohibidas(entorno):
    cliente, almacen, hechas = entorno
    assert _post(cliente, "no-es-uuid").status_code == 400
    clave = str(uuid.uuid4())
    _post(cliente, clave)
    next(iter(almacen.filas.values()))[1] = None
    r = _post(cliente, clave)
    assert r.status_code == 409 and len(hechas) == 1
    assert _post(cliente, clave, "/api/v1/jrv/JRV-001/habilitaciones").status_code == 500
    assert len(hechas) == 1


class Sesion:
    def __init__(self, status=200, error=None):
        self.status, self.error, self.visto = status, error, None

    def request(self, metodo, url, **kw):
        self.visto = (metodo, url, kw)
        if self.error:
            raise self.error
        return type("R", (), {"status_code": self.status})()


def test_cliente_pone_token_y_traza():
    sesion = Sesion(404)
    cliente = Cliente("http://electoral:5001/", token=lambda: "abc", sesion=sesion)
    app = crear_app("c")
    with app.test_request_context("/api/v1/x"):
        g.request_id = "rid"
        assert cliente.get("/procesos").status_code == 404
    metodo, url, kw = sesion.visto
    assert url == "http://electoral:5001/api/v1/procesos" and kw["timeout"]
    assert kw["headers"] == {"Authorization": "Bearer abc", "X-Request-Id": "rid"}


@pytest.mark.parametrize("sesion", [Sesion(500), Sesion(503), Sesion(error=requests.Timeout())])
def test_cliente_dependencia_caida(sesion):
    with pytest.raises(ErrorApi) as e:
        Cliente("http://x", sesion=sesion).get("/y")
    assert e.value.status == 503


@pytest.mark.parametrize("ruta", SERVICIOS, ids=lambda p: p.parent.name)
def test_openapi_de_cada_servicio_sale_autocontenido(ruta):
    documento = cargar(ruta)
    refs = []

    def recorrer(n):
        if isinstance(n, dict):
            if "$ref" in n:
                refs.append(n["$ref"])
            for v in n.values():
                recorrer(v)
        elif isinstance(n, list):
            for v in n:
                recorrer(v)

    recorrer(documento)
    assert all(r.startswith("#/components/") for r in refs)
    assert set(documento["paths"]) == set(yaml.safe_load(ruta.read_text())["paths"])
    cliente = crear_app("d", ruta).test_client()
    assert cliente.get("/openapi.json").status_code == 200
    assert b"SwaggerUIBundle" in cliente.get("/docs").data
