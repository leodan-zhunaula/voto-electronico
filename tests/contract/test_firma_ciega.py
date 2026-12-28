import base64
import json
import os
import pathlib
import shutil
import subprocess
import sys

import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

CARPETA = pathlib.Path(__file__).resolve().parents[2] / "tools" / "firma_ciega"
sys.path.insert(0, str(CARPETA))
from referencia import firmar_ciego, verificar  # noqa: E402


def _hex(s):
    return bytes.fromhex(s.removeprefix("0x"))


@pytest.fixture(scope="module")
def clave():
    return rsa.generate_private_key(public_exponent=65537, key_size=2048)


def test_verifica_el_vector_del_rfc():
    v = json.loads((CARPETA / "vectores.json").read_text())
    n, e = (int.from_bytes(_hex(v[k]), "big") for k in ("n", "e"))
    publica = rsa.RSAPublicNumbers(e, n).public_key()
    assert verificar(publica, _hex(v["msg"]), _hex(v["sig"]))
    assert not verificar(publica, _hex(v["msg"]) + b"x", _hex(v["sig"]))


@pytest.mark.parametrize("mensaje", [b"", b"\x01" * 255, b"\x01" * 257, b"\xff" * 256])
def test_rechaza_mensajes_cegados_invalidos(clave, mensaje):
    with pytest.raises(ValueError):
        firmar_ciego(clave, mensaje)


def test_la_cabina_y_python_se_entienden(clave):
    node = shutil.which("node")
    if not node or not (CARPETA / "node_modules").is_dir():
        if os.environ.get("CI"):
            pytest.fail("en CI deben estar Node y las dependencias de tools/firma_ciega")
        pytest.skip("sin Node o sin `npm ci` en tools/firma_ciega")
    pem = clave.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo).decode()
    with subprocess.Popen([node, "cliente.mjs"], cwd=CARPETA, text=True,
                          stdin=subprocess.PIPE, stdout=subprocess.PIPE) as cabina:
        def pedir(dato):
            cabina.stdin.write(json.dumps(dato) + "\n")
            cabina.stdin.flush()
            return json.loads(cabina.stdout.readline())

        cegado = base64.b64decode(pedir({"clave_publica_pem": pem})["mensaje_cegado"])
        final = pedir({"firma_cegada": base64.b64encode(firmar_ciego(clave, cegado)).decode()})
        assert cabina.wait(timeout=30) == 0
    token, firma = (base64.b64decode(final[k]) for k in ("token", "firma"))
    assert len(token) == 32
    assert verificar(clave.public_key(), token, firma)
    assert firma != firmar_ciego(clave, cegado)  # lo que vio identity no es lo que llega a la urna
