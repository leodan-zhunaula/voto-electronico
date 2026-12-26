"""Concurrencia del cierre de la urna sobre PostgreSQL real (ADR-010, ADR-011).

Usa urna_schema.sql y urna_cierre.sql tal cual. El voto sigue los pasos de IDEMPOTENCY_CONTRACT:
es una referencia de prueba, no el servicio. Requiere URNA_TEST_DSN con permiso de crear bases,
por ejemplo "host=/tmp port=5598 user=postgres dbname=postgres" en un servidor desechable.
"""
import pathlib
import time
import uuid

import pytest

from pg_comun import ESPERA, Hilo, base_temporal, esperar_bloqueo, psycopg

DB = pathlib.Path(__file__).resolve().parents[2] / "src/backend/db"
PROCESO, MESA, OTRA = "3f8c2a10-5b7e-4d1a-9c2e-1a2b3c4d5e6f", "JRV-001", "JRV-002"


@pytest.fixture
def urna():
    yield from base_temporal(DB / "urna_schema.sql")


def sentencias_cierre(mesa):
    sql = (DB / "urna_cierre.sql").read_text()
    sql = "\n".join(l for l in sql.splitlines() if not l.startswith("--"))
    sql = sql.replace(":'proceso_id'", f"'{PROCESO}'").replace(":'jrv_id'", f"'{mesa}'")
    todas = [s.strip() for s in sql.split(";") if s.strip()]
    assert todas[0].startswith("BEGIN") and todas[-1] == "COMMIT"
    return todas[1:-1]


def cerrar(dsn, mesa=MESA):
    with psycopg.connect(dsn) as c, c.transaction():
        for s in sentencias_cierre(mesa):
            c.execute(s)


def votar_en(c, token, mesa=MESA):
    """Dentro de una transaccion ya abierta."""
    c.execute("LOCK TABLE credenciales_canjeadas, papeletas, votos IN ROW EXCLUSIVE MODE")
    cerrada = c.execute("SELECT 1 FROM jrv_cerradas WHERE proceso_id=%s AND jrv_id=%s", (PROCESO, mesa)).fetchone()
    if c.execute("SELECT 1 FROM credenciales_canjeadas WHERE hash_token=%s", (token,)).fetchone():
        return 200
    if cerrada:
        return 409
    c.execute("INSERT INTO credenciales_canjeadas VALUES (%s,%s,%s,%s)", (token, PROCESO, mesa, token))
    c.execute("INSERT INTO papeletas VALUES (%s,%s,%s,'pap_pres','VALIDO')", (uuid.uuid4(), PROCESO, mesa))
    c.execute("INSERT INTO votos VALUES (%s,%s,%s,'pap_pres','opc_lista_a')", (uuid.uuid4(), PROCESO, mesa))
    return 201


def votar(dsn, token, mesa=MESA):
    with psycopg.connect(dsn) as c, c.transaction():
        return votar_en(c, token, mesa)


def filas(dsn, mesa=MESA):
    with psycopg.connect(dsn) as c:
        return [c.execute(f"SELECT count(*) FROM {t} WHERE jrv_id=%s", (mesa,)).fetchone()[0]
                for t in ("credenciales_canjeadas", "papeletas", "votos")]


def token():
    return uuid.uuid4().hex + uuid.uuid4().hex


def test_voto_en_vuelo_entra_antes_del_cierre(urna):
    with psycopg.connect(urna) as votante:
        with votante.transaction():
            assert votar_en(votante, token()) == 201
            hilo = Hilo(cerrar, urna)
            esperar_bloqueo(urna, hilo)
    hilo.resultado()
    assert filas(urna) == [1, 1, 1]


def test_voto_que_llega_durante_el_cierre_se_rechaza(urna):
    with psycopg.connect(urna) as cierre:
        with cierre.transaction():
            for s in sentencias_cierre(MESA):
                cierre.execute(s)
            hilo = Hilo(votar, urna, token())
            esperar_bloqueo(urna, hilo)
    assert hilo.resultado() == 409
    assert filas(urna) == [0, 0, 0]


def test_cierre_interrumpido_no_cierra_ni_pierde_votos(urna):
    assert votar(urna, token()) == 201
    cierre = psycopg.connect(urna)
    for s in sentencias_cierre(MESA):
        cierre.execute(s)
    cierre.close()  # la conexion cae antes del COMMIT
    assert filas(urna) == [1, 1, 1]
    assert votar(urna, token()) == 201


def test_reintentos_tras_el_cierre(urna):
    anterior = token()
    assert votar(urna, anterior) == 201
    cerrar(urna)
    cerrar(urna)
    assert votar(urna, anterior) == 200
    assert votar(urna, token()) == 409
    assert votar(urna, token(), OTRA) == 201
    assert filas(urna) == [1, 1, 1]


def test_rafaga_de_votos_con_cierre(urna):
    respuestas = []

    def votante():
        for _ in range(10):
            respuestas.append(votar(urna, token()))

    hilos = [Hilo(votante) for _ in range(20)]
    limite = time.monotonic() + ESPERA
    while len(respuestas) < 40:
        fallidos = [h for h in hilos if h.error]
        if fallidos:
            raise fallidos[0].error
        if time.monotonic() > limite or not any(h.vivo() for h in hilos):
            pytest.fail(f"la rafaga se detuvo con {len(respuestas)} respuestas")
        time.sleep(0.001)
    cerrar(urna)
    aceptados_al_cerrar = filas(urna)
    for h in hilos:
        h.resultado()
    assert len(respuestas) == 200
    assert set(respuestas) <= {201, 409}
    assert filas(urna) == aceptados_al_cerrar == [respuestas.count(201)] * 3


def contar(c, mesa):
    return c.execute("SELECT count(*) FROM papeletas WHERE jrv_id=%s", (mesa,)).fetchone()[0]


@pytest.mark.parametrize("aislamiento, bloquear, visto", [
    ("REPEATABLE READ", False, 0),   # lo que NO se debe hacer: TRUNCATE no es MVCC
    ("READ COMMITTED", True, 1)])
def test_lectura_de_otra_mesa_durante_un_cierre(urna, aislamiento, bloquear, visto):
    assert votar(urna, token(), OTRA) == 201
    with psycopg.connect(urna) as lector:
        lector.execute(f"SET TRANSACTION ISOLATION LEVEL {aislamiento}")
        lector.execute("SELECT 1 FROM jrv_cerradas")  # primera sentencia de la transaccion
        with psycopg.connect(urna) as cierre:
            with cierre.transaction():
                for s in sentencias_cierre(MESA):
                    cierre.execute(s)

                def leer():
                    if bloquear:
                        lector.execute("LOCK TABLE credenciales_canjeadas, papeletas, votos IN ACCESS SHARE MODE")
                    return contar(lector, OTRA)

                hilo = Hilo(leer)
                esperar_bloqueo(urna, hilo)
        assert hilo.resultado() == visto
