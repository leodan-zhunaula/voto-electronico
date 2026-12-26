"""Pruebas de contrato sobre ejemplos y mocks. No necesitan servicios levantados."""
import json
import pathlib
import re

import pytest
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

RAIZ = pathlib.Path(__file__).resolve().parents[2]
SPECS = RAIZ / "specs"
leer = lambda p: json.loads(p.read_text(encoding="utf-8"))
SCHEMAS = {p.name: leer(p) for p in SPECS.rglob("*.schema.json")}
REGISTRO = Registry().with_resources((s["$id"], Resource.from_contents(s)) for s in SCHEMAS.values())
EJEMPLOS = {p.name: p for p in SPECS.rglob("*.json") if p.parent.name == "examples" and p.name != "mocks.json"}
MAPA = leer(RAIZ / "tools" / "mapa_ejemplos.json")
ERRORES = sorted(n for n, s in MAPA.items() if s == "error")


def validar(nombre_schema, dato):
    Draft202012Validator(SCHEMAS[f"{nombre_schema}.schema.json"], registry=REGISTRO,
                         format_checker=FormatChecker()).validate(dato)


def claves(nodo):
    if isinstance(nodo, dict):
        for k, v in nodo.items():
            yield k
            yield from claves(v)
    elif isinstance(nodo, list):
        for v in nodo:
            yield from claves(v)


@pytest.mark.parametrize("archivo", sorted(MAPA))
def test_ejemplo_cumple_schema(archivo):
    validar(MAPA[archivo], leer(EJEMPLOS[archivo]))


@pytest.mark.parametrize("archivo", sorted(EJEMPLOS))
def test_claves_snake_case(archivo):
    # jwks, mapas por id u otras claves no-campo se revisarian aqui
    malas = [k for k in claves(leer(EJEMPLOS[archivo])) if not re.fullmatch(r"[a-z][a-z0-9_]*", k)]
    assert not malas


@pytest.mark.parametrize("archivo", ERRORES)
def test_envelope_de_error(archivo):
    cuerpo = leer(EJEMPLOS[archivo])
    assert set(cuerpo) == {"error"}
    assert set(cuerpo["error"]) == {"codigo", "mensaje", "detalles", "request_id"}
    if "urna" in archivo:
        assert cuerpo["error"]["request_id"] is None


def test_mocks_apuntan_a_ejemplos_existentes():
    faltan = [m["archivo"] for m in leer(SPECS / "contracts/examples/mocks.json")["mocks"]
              if m["archivo"] and pathlib.Path(m["archivo"]).name not in EJEMPLOS]
    assert not faltan


@pytest.mark.parametrize("clasificacion", ["BLANCO", "NULO"])
def test_sin_selecciones_si_no_es_valido(clasificacion):
    cuerpo = leer(EJEMPLOS["sufragio-request.json"])
    cuerpo["papeletas"][0].update(clasificacion=clasificacion, selecciones=["opc_x"])
    with pytest.raises(Exception):
        validar("sufragio-request", cuerpo)
