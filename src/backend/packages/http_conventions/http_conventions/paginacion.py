"""?page=1&size=20 -> {items,page,size,total} (API_CONTRACT.md)."""
from flask import request

from .errores import ErrorApi

TAMANO_MAXIMO = 100


def parametros_pagina():
    """Devuelve (page, size, offset)."""
    valores = {}
    for nombre, defecto, maximo in (("page", 1, 10**9), ("size", 20, TAMANO_MAXIMO)):
        texto = request.args.get(nombre, str(defecto))
        if not (texto.isascii() and texto.isdigit() and len(texto) <= 10
                and 1 <= int(texto) <= maximo):
            raise ErrorApi(400, detalles=[{"campo": nombre, "motivo": f"entero entre 1 y {maximo}"}])
        valores[nombre] = int(texto)
    page, size = valores["page"], valores["size"]
    return page, size, (page - 1) * size


def paginar(items, total):
    page, size, _ = parametros_pagina()
    return {"items": items, "page": page, "size": size, "total": total}
