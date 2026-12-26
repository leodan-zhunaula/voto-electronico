"""Coherencia de las cifras electorales de los ejemplos, contra la configuracion de cada papeleta."""


def _objetos(nodo, contexto=None):
    """Recorre el documento heredando proceso_id y papeleta_id."""
    contexto = dict(contexto or {})
    if isinstance(nodo, dict):
        contexto.update({k: nodo[k] for k in ("proceso_id", "papeleta_id") if k in nodo})
        yield nodo, contexto
        nodo = list(nodo.values())
    if isinstance(nodo, list):
        for hijo in nodo:
            yield from _objetos(hijo, contexto)


def configuraciones(documentos):
    """{(proceso_id, papeleta_id): configuracion} a partir de {nombre: documento}."""
    configs, errores = {}, []
    for nombre, doc in documentos.items():
        for o, ctx in _objetos(doc):
            if "min_selecciones" not in o or "max_selecciones" not in o or "opciones" not in o:
                continue
            clave = (ctx.get("proceso_id"), ctx.get("papeleta_id"))
            nueva = (o["min_selecciones"], o["max_selecciones"], o.get("modalidad"),
                     frozenset(x["opcion_id"] for x in o["opciones"]))
            if configs.setdefault(clave, nueva) != nueva:
                errores.append(f"{nombre}: configuracion distinta para {clave[1]}")
    return configs, errores


def revisar(nombre, doc, configs):
    """Errores de cifras de todo objeto con `validos` y `opciones`."""
    errores = []
    for o, ctx in _objetos(doc):
        if "validos" not in o or "opciones" not in o:
            continue
        papeleta = ctx.get("papeleta_id")
        donde = f"{nombre}: {papeleta}"
        faltan = [c for c in ("validos", "blancos", "nulos", "total", "marcas_validas") if c not in o]
        faltan += ["votos"] * any("votos" not in x for x in o["opciones"])
        if faltan:
            errores.append(f"{donde}: faltan {', '.join(faltan)}")
            continue
        validos, marcas = o["validos"], o["marcas_validas"]
        if len({x["opcion_id"] for x in o["opciones"]}) != len(o["opciones"]):
            errores.append(f"{donde}: opcion repetida")
        votos = [x["votos"] for x in o["opciones"]]
        if marcas != sum(votos):
            errores.append(f"{donde}: marcas_validas {marcas} distinto de la suma por opcion {sum(votos)}")
        if o["total"] != validos + o["blancos"] + o["nulos"]:
            errores.append(f"{donde}: total distinto de validos + blancos + nulos")
        if any(v > validos for v in votos):
            errores.append(f"{donde}: una opcion supera los validos")
        config = configs.get((ctx.get("proceso_id"), papeleta))
        if config is None:
            errores.append(f"{donde}: sin configuracion de papeleta para su proceso")
            continue
        minimo, maximo, modalidad, opciones = config
        if not validos * minimo <= marcas <= validos * maximo:
            errores.append(f"{donde}: marcas fuera de {minimo}..{maximo} por papeleta valida")
        if not {x["opcion_id"] for x in o["opciones"]} <= opciones:
            errores.append(f"{donde}: opcion que no esta en la papeleta")
        if "denominador" in o:
            esperado = "MARCAS_VALIDAS" if modalidad == "MULTISELECCION" else "VOTOS_VALIDOS"
            if o["denominador"] != esperado:
                errores.append(f"{donde}: denominador deberia ser {esperado}")
            base = marcas if o["denominador"] == "MARCAS_VALIDAS" else validos
            if any(abs(x["porcentaje"] - (round(x["votos"] * 100 / base, 2) if base else 0)) > 0.005
                   for x in o["opciones"]):
                errores.append(f"{donde}: porcentaje no corresponde al denominador")
    return errores
