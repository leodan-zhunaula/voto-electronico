"""Verificacion de un JWT: firma primero, despues tiempos y por ultimo el schema."""
import importlib.resources
import json
import os
import pathlib
import time

import jwt
from cryptography.hazmat.primitives.serialization import load_pem_public_key
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

TOLERANCIA = 30
VIGENCIA_MAXIMA = 1800


class TokenInvalido(Exception):
    pass


def _validadores():
    carpeta = importlib.resources.files(__package__) / "schemas"
    docs = {n: json.loads((carpeta / f"{n}.schema.json").read_text(encoding="utf-8"))
            for n in ("common", "jwt-usuario", "jwt-servicio")}
    registro = Registry().with_resources((d["$id"], Resource.from_contents(d)) for d in docs.values())
    return {tipo: Draft202012Validator(docs[f"jwt-{tipo.lower()}"], registry=registro,
                                       format_checker=Draft202012Validator.FORMAT_CHECKER)
            for tipo in ("USUARIO", "SERVICIO")}


class Verificador:
    """claves: {kid: clave publica RSA o su PEM}."""

    def __init__(self, claves, ahora=time.time):
        if not claves:
            raise ValueError("se necesita al menos una clave publica")
        self.claves = {kid: load_pem_public_key(c) if isinstance(c, bytes) else c
                       for kid, c in claves.items()}
        self.ahora = ahora
        self.validadores = _validadores()

    @classmethod
    def desde_entorno(cls):
        """JWT_KID y JWT_PUBLIC_KEY_FILE. Si faltan, el servicio no arranca."""
        ruta = pathlib.Path(os.environ["JWT_PUBLIC_KEY_FILE"])
        return cls({os.environ["JWT_KID"]: ruta.read_bytes()})

    def claims(self, token):
        try:
            cabecera = jwt.get_unverified_header(token)
            clave = self.claves.get(cabecera.get("kid"))
            if cabecera.get("alg") != "RS256" or clave is None:
                raise TokenInvalido()
            # Los tiempos se comprueban abajo, con las reglas del contrato.
            claims = jwt.decode(token, clave, algorithms=["RS256"], audience="dawa-api",
                                issuer="identity-jrv-service",
                                options={"verify_exp": False, "verify_iat": False,
                                         "verify_nbf": False})
        except (jwt.PyJWTError, TypeError, ValueError, RecursionError):
            raise TokenInvalido() from None
        validador = self.validadores.get(str(claims.get("tipo_token")))
        if validador is None or not validador.is_valid(claims):
            raise TokenInvalido()
        ahora, iat, exp = self.ahora(), claims["iat"], claims["exp"]
        if (exp + TOLERANCIA <= ahora or iat > ahora + TOLERANCIA
                or not 0 < exp - iat <= VIGENCIA_MAXIMA + TOLERANCIA):
            raise TokenInvalido()
        return claims
