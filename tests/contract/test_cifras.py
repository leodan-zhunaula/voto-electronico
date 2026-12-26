"""Pruebas negativas de tools/cifras.py: cada cifra inconsistente debe detectarse."""
import copy
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import cifras  # noqa: E402

CONFIG = {"proceso_id": "p1", "papeletas": [{
    "papeleta_id": "pap_x", "modalidad": "MULTISELECCION", "min_selecciones": 2, "max_selecciones": 3,
    "opciones": [{"opcion_id": i} for i in ("a", "b", "c", "d")]}]}
BUENO = {"proceso_id": "p1", "papeleta_id": "pap_x", "denominador": "MARCAS_VALIDAS",
         "validos": 10, "marcas_validas": 25, "blancos": 1, "nulos": 1, "total": 12,
         "opciones": [{"opcion_id": "a", "votos": 10, "porcentaje": 40.0},
                      {"opcion_id": "b", "votos": 10, "porcentaje": 40.0},
                      {"opcion_id": "c", "votos": 5, "porcentaje": 20.0}]}


def revisar(doc):
    configs, errores = cifras.configuraciones({"config": CONFIG})
    assert not errores
    return cifras.revisar("caso", doc, configs)


def cambiado(votos=None, **campos):
    doc = copy.deepcopy(BUENO)
    doc.update(campos)
    for opcion, v in zip(doc["opciones"], votos or []):
        opcion["votos"] = v
    return doc


def test_caso_coherente():
    assert revisar(BUENO) == []


@pytest.mark.parametrize("doc, motivo", [
    (cambiado(marcas_validas=24), "suma por opcion"),
    (cambiado(total=13), "total distinto"),
    (cambiado(votos=[11, 9, 5]), "supera los validos"),
    (cambiado(votos=[10, 5, 4], marcas_validas=19), "marcas fuera de 2..3"),
    (cambiado(validos=7, total=9, votos=[7, 7, 7], marcas_validas=22), "marcas fuera de 2..3"),
    (cambiado(denominador="VOTOS_VALIDOS"), "denominador deberia"),
    (cambiado(proceso_id="otro"), "sin configuracion"),
    (cambiado(opciones=[{"opcion_id": "z", "votos": 10, "porcentaje": 40.0}] + BUENO["opciones"][1:]),
     "no esta en la papeleta"),
])
def test_cifras_inconsistentes(doc, motivo):
    assert any(motivo in e for e in revisar(doc)), revisar(doc)


def test_campo_ausente_se_informa_sin_reventar():
    doc = cambiado()
    del doc["marcas_validas"]
    assert revisar(doc) == ["caso: pap_x: faltan marcas_validas"]


def test_opcion_repetida():
    repetidas = [BUENO["opciones"][0], BUENO["opciones"][0], BUENO["opciones"][2]]
    assert any("opcion repetida" in e for e in revisar(cambiado(opciones=repetidas)))


def test_configuraciones_contradictorias():
    otra = copy.deepcopy(CONFIG)
    otra["papeletas"][0]["max_selecciones"] = 1
    assert cifras.configuraciones({"uno": CONFIG, "dos": otra})[1]
