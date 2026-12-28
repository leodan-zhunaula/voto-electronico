"""Claves y tokens de DESARROLLO. Hace de identity en tu máquina; nunca en un despliegue.

    python tools/dev_claves.py claves
    python tools/dev_claves.py token --rol AUDITOR [--proceso ID --recinto ID --mesa ID]
    python tools/dev_claves.py token --servicio results-service

Todo queda en ~/.dawa-dev (o --dir), siempre fuera del repositorio.
"""
import argparse
import os
import pathlib
import secrets
import sys
import time
import uuid

import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from auth_middleware import TokenInvalido, Verificador

REPO = pathlib.Path(__file__).resolve().parents[1]
KID = "dev-1"


def _escribir(ruta, datos):
    """Crea el archivo ya con permisos 0600; no sobrescribe."""
    with os.fdopen(os.open(ruta, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as f:
        f.write(datos)


def claves(carpeta):
    carpeta = carpeta.expanduser().resolve()
    if carpeta == REPO or REPO in carpeta.parents:
        raise SystemExit("las claves no se guardan dentro del repositorio")
    privada, publica, entorno = (carpeta / n for n in ("jwt_privada.pem", "jwt_publica.pem", "dev.env"))
    if privada.exists():
        print(f"ya hay claves en {carpeta}; bórralas para generar otras", file=sys.stderr)
        return
    carpeta.mkdir(parents=True, exist_ok=True, mode=0o700)
    clave = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    _escribir(privada, clave.private_bytes(serialization.Encoding.PEM,
                                           serialization.PrivateFormat.PKCS8,
                                           serialization.NoEncryption()))
    _escribir(publica, clave.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo))
    _escribir(entorno, (f'JWT_KID={KID}\nJWT_PUBLIC_KEY_FILE="{publica}"\n'
                        f"SERVICE_SECRET={secrets.token_urlsafe(32)}\n"
                        "IDENTITY_URL=http://127.0.0.1:5002\n"
                        "ELECTORAL_URL=http://127.0.0.1:5001\n").encode())
    print(f"claves y dev.env en {carpeta}", file=sys.stderr)


def token(carpeta, rol=None, servicio=None, ambito=None):
    carpeta = carpeta.expanduser()
    ahora = int(time.time())
    claims = {"iss": "identity-jrv-service", "aud": "dawa-api", "iat": ahora, "exp": ahora + 1800,
              "jti": str(uuid.uuid4())}
    if servicio:
        claims |= {"sub": f"svc:{servicio}", "tipo_token": "SERVICIO"}
    else:
        claims |= {"sub": "usr_dev", "tipo_token": "USUARIO", "rol": rol, "ambito": ambito or {}}
    firmado = jwt.encode(claims, (carpeta / "jwt_privada.pem").read_bytes(), algorithm="RS256",
                         headers={"kid": KID})
    try:  # el mismo verificador de los servicios: avisa si el ámbito no vale para el rol
        Verificador({KID: (carpeta / "jwt_publica.pem").read_bytes()}).claims(firmado)
    except TokenInvalido:
        raise SystemExit("token inválido: revisa el nombre o el ámbito (AUTH_CONTRACT.md)") from None
    return firmado


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("orden", choices=["claves", "token"])
    p.add_argument("--dir", type=pathlib.Path, default=pathlib.Path("~/.dawa-dev"))
    quien = p.add_mutually_exclusive_group()
    quien.add_argument("--rol")
    quien.add_argument("--servicio")
    p.add_argument("--proceso")
    p.add_argument("--recinto")
    p.add_argument("--mesa")
    a = p.parse_args(argv)
    if a.orden == "claves":
        return claves(a.dir)
    if not (a.rol or a.servicio):
        p.error("token necesita --rol o --servicio")
    ambito = {k: v for k, v in (("proceso_id", a.proceso), ("recinto_id", a.recinto),
                                ("jrv_id", a.mesa)) if v}
    print(token(a.dir, a.rol, a.servicio, ambito))


if __name__ == "__main__":
    main()
