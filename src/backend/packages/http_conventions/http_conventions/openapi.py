"""Sirve el openapi.yaml del servicio con los schemas externos incrustados."""
import json
import pathlib

import yaml


def cargar(ruta):
    ruta = pathlib.Path(ruta).resolve()
    archivos = {}

    def leer(archivo):
        if archivo not in archivos:
            texto = archivo.read_text(encoding="utf-8")
            archivos[archivo] = yaml.safe_load(texto)  # YAML tambien lee JSON
        return archivos[archivo]

    def resolver(nodo, archivo, vistos):
        if isinstance(nodo, list):
            return [resolver(x, archivo, vistos) for x in nodo]
        if not isinstance(nodo, dict):
            return nodo
        ref = nodo.get("$ref")
        # Las referencias internas del documento principal se dejan como estan.
        if isinstance(ref, str) and not (ref.startswith("#") and archivo == ruta):
            relativa, _, puntero = ref.partition("#")
            destino = (archivo.parent / relativa).resolve() if relativa else archivo
            if (destino, puntero) in vistos:
                raise ValueError(f"referencia circular en {destino.name}")
            valor = leer(destino)
            for parte in filter(None, puntero.split("/")):
                valor = valor[parte.replace("~1", "/").replace("~0", "~")]
            return resolver(valor, destino, vistos | {(destino, puntero)})
        sobran = {"$schema", "$id"} if archivo != ruta else set()
        return {k: resolver(v, archivo, vistos) for k, v in nodo.items() if k not in sobran}

    return json.loads(json.dumps(resolver(leer(ruta), ruta, frozenset()), default=str))


PAGINA_DOCS = """<!doctype html><html lang="es"><head><meta charset="utf-8"><title>{nombre}</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui.css"></head>
<body><div id="ui"></div>
<script src="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5/swagger-ui-bundle.js"></script>
<script>SwaggerUIBundle({{url: "openapi.json", dom_id: "#ui"}})</script></body></html>"""
