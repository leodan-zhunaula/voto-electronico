import importlib.util
import pathlib
import sys
import uuid

import pytest

from auth_middleware import Verificador

RAIZ = pathlib.Path(__file__).resolve().parents[2]


def cargar(nombre, ruta, **opciones):
    """Con un nombre propio: cada servicio llama `app` a su paquete."""
    spec = importlib.util.spec_from_file_location(nombre, ruta, **opciones)
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nombre] = modulo
    spec.loader.exec_module(modulo)
    return modulo


APP = RAIZ / "src/backend/plantilla_servicio/app"
plantilla = cargar("plantilla_app", APP / "__init__.py", submodule_search_locations=[str(APP)])
dev = cargar("dev_claves", RAIZ / "tools/dev_claves.py")


class Respuesta:
    def __init__(self, status_code, cuerpo=None):
        self.status_code, self.cuerpo = status_code, cuerpo

    def json(self):
        return self.cuerpo


class Electoral:
    status, rutas = 200, None

    def __init__(self):
        self.rutas = []

    def get(self, ruta):
        self.rutas.append(ruta)
        return Respuesta(self.status, {"id": "p1"})


@pytest.fixture(scope="module")
def carpeta(tmp_path_factory):
    destino = tmp_path_factory.mktemp("dawa")
    dev.claves(destino)
    return destino


@pytest.fixture
def electoral():
    return Electoral()


@pytest.fixture
def cliente(carpeta, electoral):
    verificador = Verificador({dev.KID: (carpeta / "jwt_publica.pem").read_bytes()})
    return plantilla.crear(verificador, electoral).test_client()


def pedir(cliente, ruta, token=None):
    return cliente.get(f"/api/v1{ruta}",
                       headers={"Authorization": f"Bearer {token}"} if token else {})


def test_publica_y_salud(cliente):
    assert pedir(cliente, "/ejemplo/publico").status_code == 200
    assert cliente.get("/health").status_code == 200


def test_protegida(cliente, carpeta, electoral):
    assert pedir(cliente, "/procesos/p1/ejemplo").status_code == 401
    r = pedir(cliente, "/procesos/p1/ejemplo", dev.token(carpeta, "ADMIN_ELECTORAL"))
    assert r.status_code == 200 and r.json["proceso"] == {"id": "p1"}
    assert electoral.rutas == ["/procesos/p1"]


def test_rol_servicio_y_ambito_ajenos(cliente, carpeta, electoral):
    propio, otro = str(uuid.uuid4()), str(uuid.uuid4())
    for token in (dev.token(carpeta, "REVISOR", ambito={"proceso_id": propio}),
                  dev.token(carpeta, servicio="acta-service"),
                  dev.token(carpeta, "AUDITOR", ambito={"proceso_id": otro})):
        assert pedir(cliente, f"/procesos/{propio}/ejemplo", token).status_code == 403
    assert electoral.rutas == []


@pytest.mark.parametrize("de_electoral,esperado", [(404, 404), (401, 503), (403, 503)])
def test_fallos_de_la_dependencia(cliente, carpeta, electoral, de_electoral, esperado):
    electoral.status = de_electoral
    r = pedir(cliente, "/procesos/p1/ejemplo", dev.token(carpeta, "ADMIN_ELECTORAL"))
    assert r.status_code == esperado


def test_no_arranca_sin_configuracion(monkeypatch):
    for variable in ("JWT_KID", "JWT_PUBLIC_KEY_FILE"):
        monkeypatch.delenv(variable, raising=False)
    with pytest.raises(KeyError):
        plantilla.crear()


def test_claves_fuera_del_repositorio_y_sin_sobrescribir(carpeta):
    with pytest.raises(SystemExit):
        dev.claves(RAIZ / "secrets")
    assert not (RAIZ / "secrets").exists()
    antes = (carpeta / "jwt_privada.pem").read_bytes()
    dev.claves(carpeta)
    assert (carpeta / "jwt_privada.pem").read_bytes() == antes
    assert (carpeta / "jwt_privada.pem").stat().st_mode & 0o777 == 0o600


def test_ambito_que_no_vale_para_el_rol(carpeta):
    with pytest.raises(SystemExit):
        dev.token(carpeta, "REVISOR")
