"""Utilidades de las pruebas sobre PostgreSQL real. Sin URNA_TEST_DSN se omiten.

URNA_TEST_DSN debe apuntar a un servidor desechable con permiso de crear y borrar bases.
"""
import os
import threading
import time
import uuid

import pytest

DSN = os.environ.get("URNA_TEST_DSN")
if not DSN:
    pytest.skip("sin URNA_TEST_DSN: no se prueba PostgreSQL", allow_module_level=True)
psycopg = pytest.importorskip("psycopg")
from psycopg.conninfo import make_conninfo  # noqa: E402

# Ninguna sentencia puede quedarse esperando indefinidamente.
LIMITES = {"connect_timeout": 10, "options": "-c lock_timeout=20s -c statement_timeout=30s"}
ESPERA = 45


def base_temporal(sql):
    """Crea una base con el archivo SQL dado, entrega su DSN y la borra."""
    nombre = f"prueba_{uuid.uuid4().hex}"
    with psycopg.connect(make_conninfo(DSN, **LIMITES), autocommit=True) as admin:
        admin.execute(f"CREATE DATABASE {nombre}")
    dsn = make_conninfo(DSN, dbname=nombre, **LIMITES)
    try:
        with psycopg.connect(dsn, autocommit=True) as c:
            c.execute(sql.read_text())
        yield dsn
    finally:
        with psycopg.connect(make_conninfo(DSN, **LIMITES), autocommit=True) as admin:
            admin.execute(f"DROP DATABASE {nombre} WITH (FORCE)")


class Hilo:
    """Ejecuta en segundo plano; resultado() falla si no termina y relanza su excepcion."""

    def __init__(self, funcion, *args):
        self.salida, self.error = None, None

        def correr():
            try:
                self.salida = funcion(*args)
            except BaseException as e:  # se relanza en el hilo de la prueba
                self.error = e

        self.hilo = threading.Thread(target=correr, daemon=True)
        self.hilo.start()

    def vivo(self):
        return self.hilo.is_alive()

    def resultado(self):
        self.hilo.join(ESPERA)
        if self.hilo.is_alive():
            pytest.fail("el hilo no termino a tiempo")
        if self.error:
            raise self.error
        return self.salida


def esperar_bloqueo(dsn, hilo):
    """Vuelve cuando alguien de esta base espera un bloqueo."""
    with psycopg.connect(dsn, autocommit=True) as c:
        for _ in range(500):
            if c.execute("SELECT 1 FROM pg_stat_activity WHERE datname = current_database()"
                         " AND wait_event_type = 'Lock'").fetchone():
                return
            if not hilo.vivo():
                hilo.resultado()
                pytest.fail("termino sin esperar el bloqueo")
            time.sleep(0.01)
    pytest.fail("nadie quedo esperando el bloqueo")
