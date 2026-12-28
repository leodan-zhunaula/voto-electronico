"""Referencia de la firma ciega (RSABSSA-SHA384-PSS-Deterministic, RFC 9474).

No es codigo de ningun servicio: identity (firmar_ciego) y ballot (verificar)
pueden partir de aqui. La prueba esta en tests/contract/test_firma_ciega.py.
"""
import math
import secrets

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import padding, rsa


def firmar_ciego(clave: rsa.RSAPrivateKey, mensaje_cegado: bytes) -> bytes:
    """Operacion RSA privada sobre el mensaje cegado. ValueError si esta fuera de rango."""
    priv = clave.private_numbers()
    n, e = priv.public_numbers.n, priv.public_numbers.e
    k = (n.bit_length() + 7) // 8
    if len(mensaje_cegado) != k:
        raise ValueError("longitud incorrecta")
    m = int.from_bytes(mensaje_cegado, "big")
    if m >= n:
        raise ValueError("fuera de rango")
    # pow() no es de tiempo constante y el mensaje lo elige el cliente:
    # el servidor lo vuelve a cegar con un factor propio antes de firmar.
    while True:
        r = secrets.randbelow(n - 2) + 2
        if math.gcd(r, n) == 1:
            break
    x = m * pow(r, e, n) % n
    s1, s2 = pow(x, priv.dmp1, priv.p), pow(x, priv.dmq1, priv.q)
    s = s2 + priv.q * (priv.iqmp * (s1 - s2) % priv.p)
    s = s * pow(r, -1, n) % n
    if pow(s, e, n) != m:  # RFC 9474: no entregar una firma defectuosa
        raise RuntimeError("fallo al firmar")
    return s.to_bytes(k, "big")


def verificar(clave_publica: rsa.RSAPublicKey, token: bytes, firma: bytes) -> bool:
    """RSA-PSS comun: SHA-384, MGF1-SHA-384 y sal de 48 bytes."""
    try:
        clave_publica.verify(
            firma, token,
            padding.PSS(mgf=padding.MGF1(hashes.SHA384()), salt_length=48),
            hashes.SHA384(),
        )
    except InvalidSignature:
        return False
    return True
