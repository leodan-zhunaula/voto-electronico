"""Ambito obligatorio por rol (N3) en jwt-usuario: casos validos y negativos."""
import json
import pathlib

import pytest
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

SPECS = pathlib.Path(__file__).resolve().parents[2] / "specs"
schemas = {p.name: json.loads(p.read_text()) for p in SPECS.rglob("*.schema.json")}
registro = Registry().with_resources((s["$id"], Resource.from_contents(s)) for s in schemas.values())
validador = Draft202012Validator(schemas["jwt-usuario.schema.json"], registry=registro,
                                 format_checker=Draft202012Validator.FORMAT_CHECKER)
BASE = json.loads((SPECS / "contracts/examples/jwt-claims-presidente.json").read_text())
MESA = BASE["ambito"]
P = {"proceso_id": MESA["proceso_id"]}
PR = P | {"recinto_id": MESA["recinto_id"]}
JRV = ["PRESIDENTE_JRV", "SECRETARIO_JRV", "VOCAL_JRV", "DELEGADO"]


def valido(rol, ambito):
    return validador.is_valid(BASE | {"rol": rol, "ambito": ambito})


@pytest.mark.parametrize("rol, ambito", [
    ("ADMIN_ELECTORAL", {}), ("AUDITOR", {}), ("AUDITOR", P), ("REVISOR", P),
    ("COORDINADOR_RECINTO", PR), *[(r, MESA) for r in JRV]])
def test_ambito_valido(rol, ambito):
    assert valido(rol, ambito)


@pytest.mark.parametrize("rol, ambito", [
    ("ADMIN_ELECTORAL", P), ("AUDITOR", PR), ("REVISOR", {}), ("REVISOR", MESA),
    ("COORDINADOR_RECINTO", {}), ("COORDINADOR_RECINTO", P), ("COORDINADOR_RECINTO", MESA),
    *[(r, a) for r in JRV for a in (
        {}, P, PR, {k: v for k, v in MESA.items() if k != "recinto_id"},
        {k: v for k, v in MESA.items() if k != "proceso_id"}, MESA | {"otro": "x"})]])
def test_ambito_rechazado(rol, ambito):
    assert not valido(rol, ambito)
