"""Concurrencia de firma, codigos y cierre en identity sobre PostgreSQL (N8, N11, ADR-011).

Usa identity_schema.sql tal cual. No prueba el servicio (no existe) ni la firma RSA:
prueba quien obtiene permiso para firmar. Ver pg_comun.py para URNA_TEST_DSN.
"""
import pathlib
import uuid

import pytest

from pg_comun import Hilo, base_temporal, esperar_bloqueo, psycopg

SQL = pathlib.Path(__file__).resolve().parents[2] / "src/backend/db/identity_schema.sql"
P, A, B = "3f8c2a10-5b7e-4d1a-9c2e-1a2b3c4d5e6f", "JRV-001", "JRV-002"
h = lambda letra: letra * 64


@pytest.fixture
def db():
    for dsn in base_temporal(SQL):
        with psycopg.connect(dsn) as c:
            c.execute("INSERT INTO jrv_estado VALUES (%s,%s,'ABIERTA'), (%s,%s,'ABIERTA')", (P, A, P, B))
        yield dsn


def llamar(c, funcion, *args):
    marcas = ",".join(["%s"] * len(args))
    return c.execute(f"SELECT {funcion}({marcas})", args).fetchone()[0]


def en_tx(dsn, funcion, *args):
    with psycopg.connect(dsn) as c, c.transaction():
        return llamar(c, funcion, *args)


def habilitar(dsn, elector, codigo, mesa=A, segundos=180):
    return en_tx(dsn, "habilitar", P, mesa, elector, uuid.uuid4(), codigo, segundos)


def firmar(dsn, codigo, mensaje, mesa=A):
    return en_tx(dsn, "reclamar_firma", P, mesa, codigo, mensaje)



def a_la_vez(dsn, primera, segunda):
    """La primera queda sin confirmar mientras la segunda espera su bloqueo."""
    with psycopg.connect(dsn) as c:
        with c.transaction():
            uno = llamar(c, *primera)
            hilo = Hilo(en_tx, dsn, *segunda)
            esperar_bloqueo(dsn, hilo)
    return uno, hilo.resultado()


@pytest.mark.parametrize("segundo, esperado", [(h("2"), "OTRO_MENSAJE"), (h("1"), "REPETIDA")])
def test_dos_firmas_simultaneas_de_una_habilitacion(db, segundo, esperado):
    assert habilitar(db, "E1", h("a")) == "EMITIDA"
    args = ("reclamar_firma", P, A, h("a"))
    assert a_la_vez(db, (*args, h("1")), (*args, segundo)) == ("FIRMAR", esperado)


def test_firma_no_confirmada_no_consume_la_habilitacion(db):
    habilitar(db, "E1", h("a"))
    c = psycopg.connect(db)
    assert llamar(c, "reclamar_firma", P, A, h("a"), h("1")) == "FIRMAR"
    c.close()  # cae antes del COMMIT: nunca se entrego la firma
    assert firmar(db, h("a"), h("2")) == "FIRMAR"


def test_codigo_unico_entre_mesas(db):
    args = lambda mesa, elector: ("habilitar", P, mesa, elector, uuid.uuid4(), h("a"), 180)
    assert a_la_vez(db, args(A, "E1"), args(B, "E2")) == ("EMITIDA", "CODIGO_OCUPADO")


def test_doble_habilitacion_y_regeneracion(db):
    args = lambda codigo: ("habilitar", P, A, "E1", uuid.uuid4(), codigo, 180)
    assert a_la_vez(db, args(h("a")), args(h("b"))) == ("EMITIDA", "YA_HABILITADO")
    assert habilitar(db, "E2", h("c"), segundos=0) == "EMITIDA"
    assert firmar(db, h("c"), h("1")) == "NO_VIGENTE"
    assert habilitar(db, "E2", h("d")) == "EMITIDA"
    assert firmar(db, h("c"), h("1")) == "NO_VIGENTE"
    assert firmar(db, h("d"), h("1")) == "FIRMAR"


def test_reintento_n8_antes_y_despues_del_cierre(db):
    habilitar(db, "E1", h("a"))
    assert firmar(db, h("a"), h("1")) == "FIRMAR"
    habilitar(db, "E2", h("b"), segundos=0)
    assert en_tx(db, "iniciar_cierre", P, A) == "EN_CURSO"
    assert firmar(db, h("a"), h("1")) == "REPETIDA"
    assert firmar(db, h("a"), h("2")) == "OTRO_MENSAJE"
    assert firmar(db, h("b"), h("3")) == "NO_VIGENTE"
    assert habilitar(db, "E3", h("c")) == "MESA_NO_DISPONIBLE"
    assert en_tx(db, "iniciar_cierre", P, A) == "EN_CURSO"
    assert en_tx(db, "declarar_cierre", P, A) == "CERRADA"
    assert firmar(db, h("a"), h("1")) == "MESA_CERRADA"
    with psycopg.connect(db) as c:
        filas = c.execute("SELECT elector_ref, estado, codigo_hash, hash_mensaje, expira_en"
                          " FROM habilitaciones").fetchall()
    assert filas == [("E1", "FIRMADA", None, None, None), ("E2", "VENCIDA", None, None, None)]


def test_cierre_espera_a_la_habilitacion_en_vuelo(db):
    habilitacion = ("habilitar", P, A, "E1", uuid.uuid4(), h("a"), 180)
    assert a_la_vez(db, habilitacion, ("iniciar_cierre", P, A)) == ("EMITIDA", "CODIGOS_VIGENTES")


def test_reintento_durante_el_cierre_no_se_interbloquea(db):
    """El cierre ya tiene la mesa y todavia no la tabla: el reintento no debe tener la tabla."""
    habilitar(db, "E1", h("a"))
    firmar(db, h("a"), h("1"))
    en_tx(db, "iniciar_cierre", P, A)
    with psycopg.connect(db) as c:
        with c.transaction():
            c.execute("SELECT 1 FROM jrv_estado WHERE jrv_id = %s FOR UPDATE", (A,))
            reintento = Hilo(firmar, db, h("a"), h("1"))
            esperar_bloqueo(db, reintento)
            assert llamar(c, "declarar_cierre", P, A) == "CERRADA"
    assert reintento.resultado() == "MESA_CERRADA"


def test_reescritura_no_oculta_habilitaciones_de_otra_mesa(db):
    habilitar(db, "E1", h("b"), mesa=B)
    en_tx(db, "iniciar_cierre", P, A)

    def buscar():
        with psycopg.connect(db) as c, c.transaction():
            return c.execute("SELECT jrv FROM mesa_de_codigo(%s)", (h("b"),)).fetchall()

    with psycopg.connect(db) as c:
        with c.transaction():
            llamar(c, "declarar_cierre", P, A)
            hilo = Hilo(buscar)
            esperar_bloqueo(db, hilo)
    assert hilo.resultado() == [(B,)]
    assert firmar(db, h("b"), h("1"), mesa=B) == "FIRMAR"


def test_dos_mesas_cierran_a_la_vez(db):
    for mesa in (A, B):
        assert en_tx(db, "iniciar_cierre", P, mesa) == "EN_CURSO"
    assert a_la_vez(db, ("declarar_cierre", P, A), ("declarar_cierre", P, B)) == ("CERRADA", "CERRADA")
    cerrar_otra_vez = en_tx(db, "declarar_cierre", P, A)
    assert cerrar_otra_vez == "CERRADA"


def test_cierre_en_curso_no_admite_primera_firma(db):
    """Defensa: iniciar_cierre ya exige que no queden codigos vigentes."""
    habilitar(db, "E1", h("a"))
    with psycopg.connect(db) as c:
        c.execute("UPDATE jrv_estado SET cierre_en_curso = true WHERE jrv_id = %s", (A,))
    assert firmar(db, h("a"), h("1")) == "NO_VIGENTE"


def forzar(dsn, asignacion):
    with psycopg.connect(dsn) as c:
        c.execute(f"UPDATE habilitaciones SET {asignacion}")


@pytest.mark.parametrize("asignacion", [
    "estado = 'VENCIDA'",                                  # estado no emitido con plazo futuro
    "estado = 'VENCIDA', expira_en = NULL",
    "expira_en = NULL",                                    # EMITIDA sin plazo
    "expira_en = clock_timestamp() - interval '1 second'",
])
def test_primera_firma_rechaza_estado_invalido_o_vencido(db, asignacion):
    habilitar(db, "E1", h("a"))
    forzar(db, asignacion)
    assert firmar(db, h("a"), h("1")) == "NO_VIGENTE"
    with psycopg.connect(db) as c:
        assert c.execute("SELECT hash_mensaje FROM habilitaciones").fetchone() == (None,)


def test_primera_firma_rechaza_mensaje_nulo(db):
    habilitar(db, "E1", h("a"))
    assert firmar(db, h("a"), None) == "NO_VIGENTE"
    assert firmar(db, h("a"), h("1")) == "FIRMAR"


@pytest.mark.parametrize("asignacion", ["estado = 'VENCIDA'", "expira_en = NULL"])
def test_firma_en_espera_ve_el_estado_confirmado(db, asignacion):
    habilitar(db, "E1", h("a"))
    with psycopg.connect(db) as c:
        with c.transaction():
            c.execute(f"UPDATE habilitaciones SET {asignacion}")
            hilo = Hilo(firmar, db, h("a"), h("1"))
            esperar_bloqueo(db, hilo)
    assert hilo.resultado() == "NO_VIGENTE"


def test_codigo_que_vence_mientras_espera_no_firma(db):
    habilitar(db, "E1", h("a"), segundos=2)
    with psycopg.connect(db) as c:
        with c.transaction():
            c.execute("SELECT 1 FROM habilitaciones FOR UPDATE")
            hilo = Hilo(firmar, db, h("a"), h("1"))
            esperar_bloqueo(db, hilo)
            c.execute("SELECT pg_sleep(2.5)")
    assert hilo.resultado() == "NO_VIGENTE"


def test_regeneracion_en_vuelo_invalida_el_codigo_anterior(db):
    habilitar(db, "E1", h("a"), segundos=0)
    args = ("habilitar", P, A, "E1", uuid.uuid4(), h("b"), 180)
    assert a_la_vez(db, args, ("reclamar_firma", P, A, h("a"), h("1"))) == ("EMITIDA", "NO_VIGENTE")
    assert firmar(db, h("b"), h("1")) == "FIRMAR"


def test_vencida_sin_plazo_se_puede_regenerar(db):
    habilitar(db, "E1", h("a"))
    forzar(db, "estado = 'VENCIDA', expira_en = NULL")
    assert habilitar(db, "E1", h("b")) == "EMITIDA"
