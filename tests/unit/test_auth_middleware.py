import base64
import json
import pathlib
import threading
import time
import uuid

import jwt
import pytest
import yaml
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from flask import Blueprint, g, jsonify, request

from auth_middleware import (TokenServicio, Verificador, exigir_ambito, proteger, publico,
                             requiere)
from http_conventions import ErrorApi, crear_app

RAIZ = pathlib.Path(__file__).resolve().parents[2]
PROCESO, OTRO = str(uuid.uuid4()), str(uuid.uuid4())
MESA = {"proceso_id": PROCESO, "recinto_id": "REC-001", "jrv_id": "JRV-001"}
CLAVE = rsa.generate_private_key(public_exponent=65537, key_size=2048)  # efimera
AJENA = rsa.generate_private_key(public_exponent=65537, key_size=2048)


def firmar(cambios=None, quitar=(), clave=CLAVE, kid="k1", alg="RS256", rol="PRESIDENTE_JRV",
           ambito=MESA):
    ahora = int(time.time())
    claims = {"iss": "identity-jrv-service", "aud": "dawa-api", "sub": "usr_1",
              "tipo_token": "USUARIO", "rol": rol, "ambito": ambito, "iat": ahora,
              "exp": ahora + 1800, "jti": str(uuid.uuid4())} | (cambios or {})
    for c in quitar:
        claims.pop(c)
    return jwt.encode(claims, clave, algorithm=alg, headers={"kid": kid})


def de_servicio(nombre="acta-service", **cambios):
    return firmar({"sub": f"svc:{nombre}", "tipo_token": "SERVICIO"} | cambios,
                  quitar=("rol", "ambito"))


@pytest.fixture(scope="module")
def cliente():
    app = crear_app("prueba")
    proteger(app, Verificador({"k1": CLAVE.public_key()}))
    api = Blueprint("api", __name__)
    recintos = {(PROCESO, "JRV-001"): "REC-001", (PROCESO, "JRV-002"): "REC-002"}

    def ok():
        return jsonify(actor=g.get("actor"))

    @api.route("/jrv/<jrv_id>/estado", methods=["GET", "POST"])
    @requiere(["PRESIDENTE_JRV", "COORDINADOR_RECINTO", "ADMIN_ELECTORAL"], ["acta-service"],
              recinto_de_mesa=lambda p, j: recintos.get((p, j)))
    def estado(jrv_id):
        return ok()

    @api.get("/procesos/<id>")
    @requiere(["REVISOR"], proceso_en="id")
    def proceso(id):
        return ok()

    @api.get("/actas/<id>")
    @requiere(["PRESIDENTE_JRV"])
    def acta(id):
        exigir_ambito(proceso_id=PROCESO, jrv_id=id)
        return ok()

    @api.post("/crudo")
    @requiere(["PRESIDENTE_JRV", "ADMIN_ELECTORAL"])
    def crudo():
        return jsonify(crudo=request.get_data(as_text=True), a=request.form.get("a"))

    @api.get("/abierta")
    @publico
    def abierta():
        return ok()

    @api.get("/olvidada")
    def olvidada():
        return ok()

    app.register_blueprint(api, url_prefix="/api/v1")
    return app.test_client()


def pedir(cliente, ruta, token, metodo="get", **kw):
    return getattr(cliente, metodo)(ruta, headers={"Authorization": f"Bearer {token}"}, **kw)


ESTADO = f"/api/v1/jrv/JRV-001/estado?proceso_id={PROCESO}"


def test_token_valido(cliente):
    r = pedir(cliente, ESTADO, firmar())
    assert r.status_code == 200 and r.get_json() == {"actor": "usr_1"}


def _sin_firma():
    cabecera, cuerpo, _ = firmar().split(".")
    nula = base64.urlsafe_b64encode(json.dumps({"alg": "none", "kid": "k1"}).encode()).decode()
    return f"{nula.rstrip('=')}.{cuerpo}."


def _hs256_con_la_publica():
    """Confusion de algoritmo: HMAC usando la clave publica como secreto."""
    import hashlib
    import hmac
    pem = CLAVE.public_key().public_bytes(serialization.Encoding.PEM,
                                          serialization.PublicFormat.SubjectPublicKeyInfo)
    b = lambda d: base64.urlsafe_b64encode(d).rstrip(b"=")
    cuerpo = firmar().split(".")[1].encode()
    base = b(json.dumps({"alg": "HS256", "kid": "k1"}).encode()) + b"." + cuerpo
    return (base + b"." + b(hmac.new(pem, base, hashlib.sha256).digest())).decode()


AHORA = int(time.time())
MALOS = {
    "basura": lambda: "abc", "sin_firma": _sin_firma, "hs256": _hs256_con_la_publica,
    "otra_clave": lambda: firmar(clave=AJENA), "kid_desconocido": lambda: firmar(kid="k2"),
    "rs512": lambda: firmar(alg="RS512"),
    "vencido": lambda: firmar({"iat": AHORA - 1900, "exp": AHORA - 100}),
    "futuro": lambda: firmar({"iat": AHORA + 100, "exp": AHORA + 1900}),
    "vida_larga": lambda: firmar({"exp": AHORA + 86400}),
    "exp_texto": lambda: firmar({"exp": "mañana"}),
    "otro_iss": lambda: firmar({"iss": "otro"}), "otra_aud": lambda: firmar({"aud": "otra"}),
    "claim_extra": lambda: firmar({"admin": True}),
    "sin_exp": lambda: firmar(quitar=("exp",)), "sin_jti": lambda: firmar(quitar=("jti",)),
    "tipo_raro": lambda: firmar({"tipo_token": ["USUARIO"]}),
    "ambito_incompleto": lambda: firmar(ambito={"proceso_id": PROCESO}),
    "ambito_de_mas": lambda: firmar(rol="ADMIN_ELECTORAL"),
    "servicio_con_rol": lambda: firmar({"sub": "svc:acta-service", "tipo_token": "SERVICIO"}),
}


@pytest.mark.parametrize("caso", MALOS)
def test_token_rechazado(cliente, caso):
    r = pedir(cliente, ESTADO, MALOS[caso]())
    assert r.status_code == 401 and r.headers["WWW-Authenticate"] == "Bearer"
    assert r.get_json()["error"]["codigo"] == "NO_AUTENTICADO"


@pytest.mark.parametrize("cabecera", [None, "", "Bearer", "Basic abc", "Bearer a b"])
def test_cabecera_ausente_o_mala(cliente, cabecera):
    h = {} if cabecera is None else {"Authorization": cabecera}
    assert cliente.get(ESTADO, headers=h).status_code == 401


def test_tolerancia_de_30_segundos(cliente):
    casi = firmar({"iat": AHORA - 1800, "exp": int(time.time()) - 10})
    assert pedir(cliente, ESTADO, casi).status_code == 200


@pytest.mark.parametrize("token,status", [
    (lambda: firmar(rol="SECRETARIO_JRV"), 403),
    (lambda: de_servicio(), 200),
    (lambda: de_servicio("ocr-service"), 403),
    (lambda: firmar(rol="ADMIN_ELECTORAL", ambito={}), 200),
], ids=["rol", "servicio", "otro_servicio", "admin"])
def test_quien_entra(cliente, token, status):
    assert pedir(cliente, ESTADO, token()).status_code == status


@pytest.mark.parametrize("ruta,status", [
    (f"/api/v1/jrv/JRV-002/estado?proceso_id={PROCESO}", 403),
    (f"/api/v1/jrv/JRV-001/estado?proceso_id={OTRO}", 403),
    (f"{ESTADO}&proceso_id={OTRO}", 403),
    (f"{ESTADO}&jrv_id=JRV-002", 403),
    ("/api/v1/jrv/JRV-001/estado", 400),
])
def test_ambito_en_la_peticion(cliente, ruta, status):
    assert pedir(cliente, ruta, firmar()).status_code == status


@pytest.mark.parametrize("kw", [{"json": {"proceso_id": OTRO}}, {"data": {"proceso_id": OTRO}},
                                {"json": {"jrv_id": "JRV-002"}}], ids=["json", "form", "jrv"])
def test_ambito_en_el_cuerpo(cliente, kw):
    assert pedir(cliente, ESTADO, firmar(), "post", **kw).status_code == 403


def test_cambiar_el_content_type_no_salta_el_ambito(cliente):
    r = pedir(cliente, ESTADO, firmar(), "post", data=json.dumps({"proceso_id": OTRO}),
              content_type="text/plain")
    assert r.status_code == 403


def test_cubre_todos_los_roles_y_servicios_de_los_openapi():
    nombres = {d.name for d in RAIZ.glob("specs/servicios/*-service")}
    for f in RAIZ.glob("specs/servicios/*/openapi.yaml"):
        for operaciones in yaml.safe_load(f.read_text(encoding="utf-8"))["paths"].values():
            for op in operaciones.values():
                if isinstance(op, dict) and (op.get("x-roles") or op.get("x-servicios")):
                    requiere(op.get("x-roles", []), op.get("x-servicios", []))
                    assert set(op.get("x-servicios", [])) <= nombres, f


@pytest.mark.parametrize("mesa,status", [("JRV-001", 200), ("JRV-002", 403), ("JRV-009", 403)])
def test_coordinador_solo_su_recinto(cliente, mesa, status):
    token = firmar(rol="COORDINADOR_RECINTO",
                   ambito={"proceso_id": PROCESO, "recinto_id": "REC-001"})
    assert pedir(cliente, f"/api/v1/jrv/{mesa}/estado?proceso_id={PROCESO}",
                 token).status_code == status


def test_proceso_en_la_ruta_y_en_el_dato(cliente):
    revisor = firmar(rol="REVISOR", ambito={"proceso_id": PROCESO})
    assert pedir(cliente, f"/api/v1/procesos/{PROCESO}", revisor).status_code == 200
    assert pedir(cliente, f"/api/v1/procesos/{OTRO}", revisor).status_code == 403
    assert pedir(cliente, "/api/v1/actas/JRV-001", firmar()).status_code == 200
    assert pedir(cliente, "/api/v1/actas/JRV-002", firmar()).status_code == 403


def test_lo_no_declarado_queda_cerrado(cliente):
    assert cliente.get("/api/v1/abierta").status_code == 200
    assert pedir(cliente, "/api/v1/olvidada", firmar()).status_code == 500
    assert cliente.get("/health").status_code == 200


@pytest.mark.parametrize("kw", [{}, {"roles": ["ADMIN"]}])
def test_declaracion_invalida(kw):
    with pytest.raises(ValueError):
        requiere(**kw)


def test_los_schemas_del_paquete_son_los_del_contrato():
    propios = RAIZ / "src/backend/packages/auth_middleware/auth_middleware/schemas"
    for f in propios.glob("*.json"):
        assert f.read_bytes() == (RAIZ / "specs/contracts/schemas" / f.name).read_bytes(), f.name


class Identidad:
    def __init__(self):
        self.llamadas, self.status, self.caida = [], 200, False

    def post(self, ruta, json):
        self.llamadas.append((ruta, json))
        if self.caida:
            raise ErrorApi(503)
        cuerpo = {"access_token": f"t{len(self.llamadas)}", "expira_en": 1800}
        return type("R", (), {"status_code": self.status, "json": lambda _: cuerpo})()


def test_token_de_servicio_se_reutiliza_y_aguanta_una_caida():
    identidad, reloj = Identidad(), [0.0]
    token = TokenServicio("acta-service", "s3creto", identidad, reloj=lambda: reloj[0])
    assert token() == token() == "t1" and len(identidad.llamadas) == 1
    assert identidad.llamadas[0] == ("/auth/servicio",
                                     {"servicio": "acta-service", "secreto": "s3creto"})
    reloj[0], identidad.caida = 1750, True
    assert token() == "t1"  # por renovar, identity caido y aun vigente
    reloj[0] = 1801
    with pytest.raises(ErrorApi):
        token()
    identidad.caida, reloj[0] = False, 1810
    assert token().startswith("t")
    identidad.status, reloj[0] = 401, 10_000
    with pytest.raises(ErrorApi) as e:
        token()
    assert e.value.status == 503 and "s3creto" not in str(e.value.detalles)


@pytest.mark.parametrize("cuerpo,status", [("[" * 100000 + "]" * 100000, 400), ("{roto", 200)],
                         ids=["anidado", "roto"])
def test_cuerpo_raro_no_da_500(cliente, cuerpo, status):
    r = pedir(cliente, ESTADO, firmar(), "post", data=cuerpo, content_type="application/json")
    assert r.status_code == status


def test_en_get_el_proceso_va_en_la_url(cliente):
    r = pedir(cliente, "/api/v1/jrv/JRV-001/estado", firmar(), json={"proceso_id": PROCESO})
    assert r.status_code == 400


def test_exigir_ambito_no_admite_llamadas_mal_escritas():
    with pytest.raises(TypeError):
        exigir_ambito(jrv="JRV-001")
    with pytest.raises(ValueError):
        exigir_ambito()


def test_token_de_servicio_no_hace_cola_con_identity_lento():
    entro, soltar = threading.Event(), threading.Event()

    class Lenta(Identidad):
        def post(self, ruta, json):
            if self.llamadas:
                entro.set()
                soltar.wait(5)
            return super().post(ruta, json)

    reloj = [0.0]
    token = TokenServicio("acta-service", "s", Lenta(), reloj=lambda: reloj[0])
    assert token() == "t1"
    reloj[0] = 1750
    hilo = threading.Thread(target=token)
    hilo.start()
    assert entro.wait(5)
    assert token() == "t1"  # vuelve sin esperar al hilo que renueva
    soltar.set()
    hilo.join(5)


def test_token_de_servicio_espera_tras_un_fallo_y_rechaza_vacios():
    identidad, reloj = Identidad(), [0.0]
    identidad.status = 500
    token = TokenServicio("acta-service", "s", identidad, reloj=lambda: reloj[0])
    for _ in range(3):
        with pytest.raises(ErrorApi):
            token()
    assert len(identidad.llamadas) == 1

    class Nula(Identidad):
        def post(self, ruta, json):
            return type("R", (), {"status_code": 200, "json": lambda _: {
                "access_token": None, "expira_en": 1800}})()

    with pytest.raises(ErrorApi):
        TokenServicio("acta-service", "s", Nula())()


def test_configuracion_desde_el_entorno(tmp_path, monkeypatch):
    pem = tmp_path / "publica"
    pem.write_bytes(CLAVE.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo))
    monkeypatch.setenv("JWT_PUBLIC_KEY_FILE", str(pem))
    monkeypatch.setenv("JWT_KID", "k1")
    assert Verificador.desde_entorno().claims(firmar())["sub"] == "usr_1"
    monkeypatch.setenv("IDENTITY_URL", "http://identity:5002")
    monkeypatch.setenv("SERVICE_SECRET", "s")
    assert TokenServicio.desde_entorno("acta-service").nombre == "acta-service"
    monkeypatch.delenv("JWT_KID")
    with pytest.raises(KeyError):
        Verificador.desde_entorno()


@pytest.mark.parametrize("tipo", ["multipart/form-data", "application/x-www-form-urlencoded"])
def test_un_json_disfrazado_de_formulario_no_salta_el_ambito(cliente, tipo):
    """Sin boundary, Flask no consume el cuerpo y la vista aun podria leerlo como JSON."""
    r = pedir(cliente, ESTADO, firmar(), "post", data=json.dumps({"jrv_id": "JRV-002"}),
              content_type=tipo)
    assert r.status_code == 403


@pytest.mark.parametrize("rol,ambito", [("PRESIDENTE_JRV", MESA), ("ADMIN_ELECTORAL", {})])
def test_el_paquete_no_consume_el_cuerpo_de_un_formulario(cliente, rol, ambito):
    """La huella de Idempotency-Key usa get_data: no puede quedar vacia segun el rol."""
    r = pedir(cliente, f"/api/v1/crudo?proceso_id={PROCESO}", firmar(rol=rol, ambito=ambito),
              "post", data="a=1", content_type="application/x-www-form-urlencoded")
    assert r.get_json() == {"crudo": "a=1", "a": "1"}


def test_un_dato_sin_identificador_no_abre_el_ambito(cliente):
    with cliente.application.test_request_context():
        g.ambito = MESA
        with pytest.raises(ErrorApi):
            exigir_ambito(proceso_id=PROCESO, jrv_id=None)
        g.ambito = {"proceso_id": PROCESO}
        exigir_ambito(proceso_id=PROCESO, jrv_id=None)  # el ambito no tiene jrv_id


def test_token_de_servicio_espera_aunque_el_fallo_tarde():
    """El plazo se cuenta desde que falla, no desde que empezo la llamada."""
    reloj = [0.0]

    class Agotada(Identidad):
        def post(self, ruta, json):
            self.llamadas.append(ruta)
            reloj[0] += 10  # tiempo agotado
            raise ErrorApi(503)

    identidad = Agotada()
    token = TokenServicio("acta-service", "s", identidad, reloj=lambda: reloj[0])
    for _ in range(3):
        with pytest.raises(ErrorApi):
            token()
    assert len(identidad.llamadas) == 1


def test_token_de_servicio_no_mezcla_token_viejo_con_vencimiento_nuevo():
    """Otro hilo renueva justo despues de que este lee el estado."""
    class Intercalado(TokenServicio):
        renovar_al_leer = False

        def __getattribute__(self, nombre):
            valor = super().__getattribute__(nombre)
            if nombre in ("_token", "_estado") and super().__getattribute__("renovar_al_leer"):
                self.renovar_al_leer = False
                self._renovar()
            return valor

    reloj = [0.0]
    token = Intercalado("acta-service", "s", Identidad(), reloj=lambda: reloj[0])
    assert token() == "t1"
    reloj[0], token.renovar_al_leer = 5000, True
    assert token() == "t2"  # nunca el t1 vencido
