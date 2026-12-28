"""Convenciones HTTP comunes (N25, N30). Sin logica de negocio."""
from .app import crear_app, es_sensible
from .cliente import Cliente
from .errores import ErrorApi
from .idempotencia import AlmacenPostgres, idempotente
from .paginacion import paginar, parametros_pagina

__all__ = ["AlmacenPostgres", "Cliente", "ErrorApi", "crear_app", "es_sensible",
           "idempotente", "paginar", "parametros_pagina"]
