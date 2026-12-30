"""Permisos por ruta. Lo que no se declara queda cerrado."""
import functools
import json
import logging

from flask import current_app, g, request

from http_conventions import ErrorApi

from .token import TokenInvalido

ROLES = frozenset({"ADMIN_ELECTORAL", "COORDINADOR_RECINTO", "PRESIDENTE_JRV", "SECRETARIO_JRV",
                   "VOCAL_JRV", "DELEGADO", "REVISOR", "AUDITOR"})
_MARCA = "_dawa_acceso"
_OMITIDO = object()


def proteger(app, verificador):
    """Obliga a que toda ruta /api/v1 declare @requiere o @publico."""
    app.extensions["dawa_verificador"] = verificador

    @app.before_request
    def declarada():
        regla = request.url_rule
        if (regla and regla.rule.startswith("/api/v1/") and request.method != "OPTIONS"
                and not hasattr(app.view_functions[request.endpoint], _MARCA)):
            logging.getLogger("dawa.auth").error("ruta sin @requiere ni @publico: %s", regla.rule)
            raise RuntimeError("ruta sin declarar")


def publico(vista):
    """Ruta sin JWT: cabina, urna, login y consulta publica."""
    setattr(vista, _MARCA, "publico")
    return vista


def _no_autenticado():
    return ErrorApi(401, cabeceras={"WWW-Authenticate": "Bearer"})


def _claims():
    partes = request.headers.get("Authorization", "").split()
    if len(partes) != 2 or partes[0].lower() != "bearer":
        raise _no_autenticado()
    try:
        return current_app.extensions["dawa_verificador"].claims(partes[1])
    except TokenInvalido:
        raise _no_autenticado() from None


def _cuerpo_json():
    """El cuerpo como objeto JSON, sea cual sea su Content-Type, sin tocar la cache de Flask.

    Tambien en formularios: get_data() va antes que request.form para que el cuerpo quede
    guardado y la vista lea lo mismo que se reviso aqui.
    """
    try:
        cuerpo = json.loads(request.get_data() or b"null")
    except RecursionError:
        raise ErrorApi(400, detalles=[{"campo": "cuerpo", "motivo": "demasiado anidado"}]) from None
    except ValueError:
        return {}
    return cuerpo if isinstance(cuerpo, dict) else {}


def _en_url(nombre):
    encontrados = list(request.args.getlist(nombre))
    if nombre in (request.view_args or {}):
        encontrados.append(request.view_args[nombre])
    return encontrados


def _en_cuerpo(nombre, cuerpo):
    return list(request.form.getlist(nombre)) + ([cuerpo[nombre]] if nombre in cuerpo else [])


def exigir_ambito(*, proceso_id=_OMITIDO, recinto_id=_OMITIDO, jrv_id=_OMITIDO):
    """Para datos cargados de la base: exigir_ambito(proceso_id=..., jrv_id=...) -> 403.

    Un token de servicio no tiene ambito. Las claves que el ambito no tiene no limitan;
    una que si tiene, pasada como None, se rechaza.
    """
    recurso = {n: v for n, v in (("proceso_id", proceso_id), ("recinto_id", recinto_id),
                                 ("jrv_id", jrv_id)) if v is not _OMITIDO}
    if not recurso:
        raise ValueError("exigir_ambito necesita al menos un identificador")
    for nombre, valor in recurso.items():
        if nombre in g.ambito and g.ambito[nombre] != str(valor):
            raise ErrorApi(403)


def requiere(roles=(), servicios=(), proceso_en=None, recinto_de_mesa=None):
    """roles y servicios: los x-roles y x-servicios de la ruta en tu openapi.yaml.

    proceso_en: parametro de ruta que es el proceso (p. ej. "id" en /procesos/<id>).
    recinto_de_mesa(proceso_id, jrv_id): obligatorio si el COORDINADOR_RECINTO entra
    a una ruta de mesa.
    """
    roles, servicios = frozenset(roles), frozenset(f"svc:{s}" for s in servicios)
    if roles - ROLES:
        raise ValueError(f"roles desconocidos: {sorted(roles - ROLES)}")
    if not roles and not servicios:
        raise ValueError("@requiere necesita roles o servicios; para rutas abiertas, @publico")

    def decorar(vista):
        @functools.wraps(vista)
        def envuelta(*args, **kwargs):
            claims = _claims()
            if claims["tipo_token"] == "SERVICIO":
                if claims["sub"] not in servicios:
                    raise ErrorApi(403)
                rol, ambito = None, {}
            else:
                rol, ambito = claims["rol"], claims["ambito"]
                if rol not in roles:
                    raise ErrorApi(403)
            g.claims, g.rol, g.ambito, g.actor = claims, rol, ambito, claims["sub"]

            de_mesa = "jrv_id" in (request.view_args or {})
            if de_mesa and "COORDINADOR_RECINTO" in roles and recinto_de_mesa is None:
                raise RuntimeError("falta recinto_de_mesa para el coordinador")
            cuerpo = _cuerpo_json() if ambito else {}
            for nombre, propio in ambito.items():
                if any(v != propio for v in _en_url(nombre) + _en_cuerpo(nombre, cuerpo)):
                    raise ErrorApi(403)
            if proceso_en and "proceso_id" in ambito:
                exigir_ambito(proceso_id=request.view_args[proceso_en])

            if rol and de_mesa and "proceso_id" in ambito:
                # jrv_id solo es unico dentro de un proceso.
                procesos = _en_url("proceso_id")
                if request.method not in ("GET", "HEAD"):
                    procesos += _en_cuerpo("proceso_id", cuerpo)
                if not procesos:
                    raise ErrorApi(400, detalles=[{"campo": "proceso_id", "motivo": "obligatorio"}])
                if rol == "COORDINADOR_RECINTO":
                    if recinto_de_mesa(procesos[0], request.view_args["jrv_id"]) != ambito["recinto_id"]:
                        raise ErrorApi(403)
            return vista(*args, **kwargs)

        setattr(envuelta, _MARCA, (roles, servicios))
        return envuelta

    return decorar
