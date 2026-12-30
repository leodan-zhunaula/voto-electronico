"""Simulacion aislada: cada actor intenta entrar a todas las rutas protegidas de los OpenAPI.

Laboratorio en memoria con claves RSA efimeras; no hay servicios, red ni base de datos.
Comprueba el paquete comun, no las reglas que cada servicio aplica sobre sus datos.
"""
import pathlib
import re
import time
import uuid

import jwt
import pytest
import yaml
from cryptography.hazmat.primitives.asymmetric import rsa
from flask import Blueprint, jsonify, request

from auth_middleware import Verificador, exigir_ambito, proteger, requiere
from http_conventions import crear_app

RAIZ = pathlib.Path(__file__).resolve().parents[2]
PROCESO, OTRO = str(uuid.uuid4()), str(uuid.uuid4())
CLAVE = rsa.generate_private_key(public_exponent=65537, key_size=2048)
ATACANTE = rsa.generate_private_key(public_exponent=65537, key_size=2048)
MESA = {"proceso_id": PROCESO, "recinto_id": "REC-001", "jrv_id": "JRV-001"}
AMBITOS = {
    "ADMIN_ELECTORAL": {},
    "AUDITOR": {"proceso_id": PROCESO},
    "REVISOR": {"proceso_id": PROCESO},
    "COORDINADOR_RECINTO": {"proceso_id": PROCESO, "recinto_id": "REC-001"},
    "PRESIDENTE_JRV": MESA, "SECRETARIO_JRV": MESA, "VOCAL_JRV": MESA, "DELEGADO": MESA,
}
SERVICIOS = sorted(d.name for d in RAIZ.glob("specs/servicios/*-service"))


def token(rol=None, servicio=None, clave=CLAVE, **cambios):
    ahora = int(time.time())
    claims = {"iss": "identity-jrv-service", "aud": "dawa-api", "iat": ahora, "exp": ahora + 1800,
              "jti": str(uuid.uuid4())}
    if servicio:
        claims |= {"sub": f"svc:{servicio}", "tipo_token": "SERVICIO"}
    else:
        claims |= {"sub": f"usr_{rol}", "tipo_token": "USUARIO", "rol": rol,
                   "ambito": AMBITOS[rol]}
    return jwt.encode(claims | cambios, clave, algorithm="RS256", headers={"kid": "k1"})


def laboratorio():
    """Una app por servicio con las rutas y permisos declarados en su OpenAPI."""
    rutas = []
    for archivo in sorted(RAIZ.glob("specs/servicios/*/openapi.yaml")):
        app = crear_app(archivo.parent.name)
        proteger(app, Verificador({"k1": CLAVE.public_key()}))
        api = Blueprint("api", __name__)
        cliente = app.test_client()
        for ruta, ops in yaml.safe_load(archivo.read_text(encoding="utf-8"))["paths"].items():
            for metodo, op in ops.items():
                if not isinstance(op, dict):
                    continue
                roles, servicios = op.get("x-roles", []), op.get("x-servicios", [])
                if not roles and not servicios:
                    continue

                def vista(**_):
                    return jsonify(ok=True)

                decorada = requiere(
                    roles, servicios,
                    proceso_en="id" if ruta.startswith("/procesos/{id}") else None,
                    recinto_de_mesa=lambda p, j: {"JRV-001": "REC-001"}.get(j))(vista)
                api.add_url_rule(re.sub(r"\{(\w+)\}", r"<\1>", ruta),
                                 f"{metodo}_{ruta}".replace(".", "_"), decorada,
                                 methods=[metodo.upper()])
                rutas.append((cliente, metodo.upper(), ruta, set(roles), set(servicios)))
        app.register_blueprint(api, url_prefix="/api/v1")
    return rutas


RUTAS = laboratorio()


def pedir(cliente, metodo, ruta, credencial, jrv="JRV-001", proceso=PROCESO, extra=""):
    valores = {"jrv_id": jrv, "recinto_id": "REC-001",
               "id": proceso if ruta.startswith("/procesos/") else "x1"}
    url = "/api/v1" + re.sub(r"\{(\w+)\}", lambda m: valores.get(m[1], "x1"), ruta)
    return cliente.open(f"{url}?proceso_id={proceso}{extra}", method=metodo,
                        headers={"Authorization": f"Bearer {credencial}"}).status_code


def test_hay_rutas_que_atacar():
    assert len(RUTAS) > 100


@pytest.mark.parametrize("rol", AMBITOS)
def test_un_rol_solo_entra_donde_el_contrato_lo_admite(rol):
    credencial = token(rol)
    for cliente, metodo, ruta, roles, _ in RUTAS:
        assert pedir(cliente, metodo, ruta, credencial) == (200 if rol in roles else 403), ruta


@pytest.mark.parametrize("servicio", SERVICIOS)
def test_un_servicio_solo_entra_donde_el_contrato_lo_admite(servicio):
    credencial = token(servicio=servicio)
    for cliente, metodo, ruta, _, servicios in RUTAS:
        esperado = 200 if servicio in servicios else 403
        assert pedir(cliente, metodo, ruta, credencial) == esperado, ruta


@pytest.mark.parametrize("falso", [
    lambda: token("ADMIN_ELECTORAL", clave=ATACANTE),
    lambda: token(servicio="identity-jrv-service", clave=ATACANTE),
    lambda: token("VOCAL_JRV", ambito={}),
    lambda: token("VOCAL_JRV", admin=True),
    lambda: token("VOCAL_JRV", exp=int(time.time()) + 10**6),
], ids=["admin_firma_ajena", "servicio_firma_ajena", "sin_ambito", "claim_extra", "eterno"])
def test_un_token_falso_no_entra_en_ninguna_ruta(falso):
    credencial = falso()
    for cliente, metodo, ruta, _, _ in RUTAS:
        assert pedir(cliente, metodo, ruta, credencial) == 401, ruta


@pytest.mark.parametrize("rol", [r for r, a in AMBITOS.items() if a])
def test_nadie_sale_de_su_proceso_ni_de_su_mesa(rol):
    credencial = token(rol)
    for cliente, metodo, ruta, roles, _ in RUTAS:
        if rol not in roles:
            continue
        assert pedir(cliente, metodo, ruta, credencial, proceso=OTRO) == 403, ruta
        assert pedir(cliente, metodo, ruta, credencial, extra=f"&proceso_id={OTRO}") == 403, ruta
        if "{jrv_id}" in ruta and "recinto_id" in AMBITOS[rol]:
            assert pedir(cliente, metodo, ruta, credencial, jrv="JRV-002") == 403, ruta


def test_un_id_anidado_solo_lo_frena_el_servicio():
    """Limite conocido: el paquete lee el primer nivel; el servicio valida lo que carga."""
    app = crear_app("limite")
    proteger(app, Verificador({"k1": CLAVE.public_key()}))
    api = Blueprint("api", __name__)

    @api.post("/sin-comprobar")
    @requiere(["VOCAL_JRV"])
    def sin_comprobar():
        return jsonify(ok=True)

    @api.post("/comprobando")
    @requiere(["VOCAL_JRV"])
    def comprobando():
        exigir_ambito(jrv_id=request.get_json()["mesa"]["jrv_id"])
        return jsonify(ok=True)

    app.register_blueprint(api, url_prefix="/api/v1")
    cliente = app.test_client()
    pedido = {"headers": {"Authorization": f"Bearer {token('VOCAL_JRV')}"},
              "json": {"mesa": {"jrv_id": "JRV-002"}}}
    assert cliente.post("/api/v1/sin-comprobar", **pedido).status_code == 200
    assert cliente.post("/api/v1/comprobando", **pedido).status_code == 403
