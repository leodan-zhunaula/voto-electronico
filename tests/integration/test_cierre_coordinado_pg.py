"""Fallos entre las transacciones de identity y ballot al cerrar (ADR-011), con las dos bases.

No hay servicios: se ejecutan las transacciones de referencia en el orden de ADR-011 y se corta
entre ellas. El token representa la unica credencial que sale de la unica emision autorizada.
"""
import pytest

from pg_comun import base_temporal, psycopg
from test_identity_firma_pg import A, P, SQL, en_tx, firmar, h, habilitar, llamar
from test_urna_cierre_pg import DB, cerrar, filas, sentencias_cierre, token, votar


@pytest.fixture
def bases():
    for identity in base_temporal(SQL):
        for urna in base_temporal(DB / "urna_schema.sql"):
            with psycopg.connect(identity) as c:
                c.execute("INSERT INTO jrv_estado VALUES (%s,%s,'ABIERTA')", (P, A))
            for elector, codigo in (("E1", h("a")), ("E2", h("b"))):
                assert habilitar(identity, elector, codigo) == "EMITIDA"
                assert firmar(identity, codigo, h("1")) == "FIRMAR"
            yield identity, urna


def sin_credenciales_nuevas(identity):
    assert habilitar(identity, "E3", h("c")) == "MESA_NO_DISPONIBLE"
    assert firmar(identity, h("a"), h("2")) == "OTRO_MENSAJE"


def test_identity_cae_antes_de_llamar_a_ballot(bases):
    identity, urna = bases
    assert en_tx(identity, "iniciar_cierre", P, A) == "EN_CURSO"
    sin_credenciales_nuevas(identity)
    assert firmar(identity, h("a"), h("1")) == "REPETIDA"
    assert votar(urna, token()) == 201  # ballot aun no cerro: la credencial firmada vale
    assert en_tx(identity, "iniciar_cierre", P, A) == "EN_CURSO"
    cerrar(urna)
    assert en_tx(identity, "declarar_cierre", P, A) == "CERRADA"
    assert filas(urna) == [1, 1, 1]


def test_ballot_cae_durante_el_cierre(bases):
    identity, urna = bases
    en_tx(identity, "iniciar_cierre", P, A)
    c = psycopg.connect(urna)
    for s in sentencias_cierre(A):
        c.execute(s)
    c.close()  # sin COMMIT
    assert votar(urna, token()) == 201
    cerrar(urna)
    assert votar(urna, token()) == 409


def test_identity_cae_despues_del_cierre_de_ballot(bases):
    identity, urna = bases
    usado, sin_usar = token(), token()
    assert votar(urna, usado) == 201
    en_tx(identity, "iniciar_cierre", P, A)
    cerrar(urna)
    sin_credenciales_nuevas(identity)
    assert firmar(identity, h("b"), h("1")) == "REPETIDA"  # N8: la misma, no otra
    assert votar(urna, sin_usar) == 409
    assert votar(urna, usado) == 200
    assert en_tx(identity, "iniciar_cierre", P, A) == "EN_CURSO"
    cerrar(urna)
    assert en_tx(identity, "declarar_cierre", P, A) == "CERRADA"
    assert filas(urna) == [1, 1, 1]
    assert firmar(identity, h("b"), h("1")) == "MESA_CERRADA"


def test_identity_cae_dentro_de_la_segunda_transaccion(bases):
    identity, urna = bases
    en_tx(identity, "iniciar_cierre", P, A)
    cerrar(urna)
    c = psycopg.connect(identity)
    assert llamar(c, "declarar_cierre", P, A) == "CERRADA"
    c.close()  # sin COMMIT: la mesa sigue ABIERTA y no se pierde nada
    assert firmar(identity, h("a"), h("1")) == "REPETIDA"
    sin_credenciales_nuevas(identity)
    assert votar(urna, token()) == 409
    assert en_tx(identity, "declarar_cierre", P, A) == "CERRADA"


def test_sin_iniciar_no_se_declara_cerrada(bases):
    identity, _ = bases
    assert en_tx(identity, "declarar_cierre", P, A) == "SIN_INICIAR"
