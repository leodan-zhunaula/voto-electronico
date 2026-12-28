"""AlmacenPostgres de http_conventions sobre PostgreSQL real."""
import pathlib
import uuid

import pytest
from pg_comun import Hilo, base_temporal, psycopg

from http_conventions import AlmacenPostgres

SQL = (pathlib.Path(__file__).resolve().parents[2]
       / "src/backend/packages/http_conventions/http_conventions/idempotency_keys.sql")


@pytest.fixture
def dsn():
    yield from base_temporal(SQL)


def _almacen(dsn):
    return AlmacenPostgres(lambda: psycopg.connect(dsn))


def test_reservar_guardar_y_repetir(dsn):
    a, ambito = _almacen(dsn), ("POST /x", "usr_1", str(uuid.uuid4()))
    r = str(uuid.uuid4())
    assert a.reservar(ambito, "h" * 64, r) is None
    assert a.reservar(ambito, "h" * 64, str(uuid.uuid4()))[1] is None  # en curso
    a.guardar(ambito, r, 201, "application/json", b"{}")
    huella, status, tipo, cuerpo = a.reservar(ambito, "h" * 64, str(uuid.uuid4()))
    assert (huella, status, tipo, bytes(cuerpo)) == ("h" * 64, 201, "application/json", b"{}")


def test_solo_una_de_las_simultaneas_gana(dsn):
    a, ambito = _almacen(dsn), ("POST /x", "usr_1", str(uuid.uuid4()))
    hilos = [Hilo(a.reservar, ambito, "h" * 64, str(uuid.uuid4())) for _ in range(8)]
    assert [h.resultado() for h in hilos].count(None) == 1


@pytest.mark.parametrize("edad,con_respuesta,libre", [
    ("1 minute", False, False), ("10 minutes", False, True),
    ("10 minutes", True, False), ("25 hours", True, True)])
def test_caducidad(dsn, edad, con_respuesta, libre):
    a, ambito = _almacen(dsn), ("POST /x", "usr_1", str(uuid.uuid4()))
    vieja = str(uuid.uuid4())
    a.reservar(ambito, "h" * 64, vieja)
    if con_respuesta:
        a.guardar(ambito, vieja, 201, "text/plain", b"ok")
    with psycopg.connect(dsn) as c:
        c.execute("UPDATE idempotency_keys SET creado_en = now() - %s::interval", (edad,))
    nueva = str(uuid.uuid4())
    assert (a.reservar(ambito, "h" * 64, nueva) is None) is libre
    if libre:  # la peticion abandonada ya no puede pisar ni borrar la nueva
        a.guardar(ambito, vieja, 500, "x", b"viejo")
        a.liberar(ambito, vieja)
        assert a.reservar(ambito, "h" * 64, str(uuid.uuid4()))[1] is None
