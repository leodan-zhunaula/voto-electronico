"""Autenticacion y permisos comunes (AUTH_CONTRACT.md, N3, N17, N30). Sin logica de negocio."""
from .acceso import exigir_ambito, proteger, publico, requiere
from .servicio import TokenServicio
from .token import TokenInvalido, Verificador

__all__ = ["TokenInvalido", "TokenServicio", "Verificador", "exigir_ambito", "proteger",
           "publico", "requiere"]
