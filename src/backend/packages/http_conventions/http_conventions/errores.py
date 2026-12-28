"""Envelope de error unico (ERROR_CONTRACT.md)."""
from flask import g, jsonify

CODIGOS = {
    400: "SOLICITUD_INVALIDA", 401: "NO_AUTENTICADO", 403: "AMBITO_NO_AUTORIZADO",
    404: "NO_ENCONTRADO", 405: "SOLICITUD_INVALIDA", 409: "CONFLICTO_ESTADO",
    413: "ARCHIVO_GRANDE", 415: "TIPO_NO_PERMITIDO", 422: "REGLA_NEGOCIO",
    429: "DEMASIADOS_INTENTOS", 500: "ERROR_INTERNO", 503: "DEPENDENCIA_NO_DISPONIBLE",
}
# Mensajes fijos: nunca se repite texto de la peticion ni de una excepcion.
MENSAJES = {
    400: "Solicitud mal formada", 401: "No autenticado", 403: "No autorizado",
    404: "No existe", 405: "Método no permitido", 409: "Conflicto de estado",
    413: "Archivo demasiado grande", 415: "Tipo de contenido no permitido",
    422: "Regla de negocio incumplida", 429: "Demasiados intentos",
    500: "Error interno", 503: "Dependencia no disponible",
}


class ErrorApi(Exception):
    """Error que la ruta lanza y el paquete convierte en respuesta.

    En urna y cabina, `detalles` no debe repetir tokens ni selecciones.
    """

    def __init__(self, status, codigo=None, mensaje=None, detalles=(), cabeceras=None):
        super().__init__(codigo or CODIGOS.get(status, "ERROR_INTERNO"))
        self.status = status
        self.codigo = codigo or CODIGOS.get(status, "ERROR_INTERNO")
        self.mensaje = mensaje or MENSAJES.get(status, "Error")
        self.detalles = [{"campo": d["campo"], "motivo": d["motivo"]} for d in detalles]
        self.cabeceras = cabeceras or {}


def respuesta_error(e):
    r = jsonify(error={"codigo": e.codigo, "mensaje": e.mensaje, "detalles": e.detalles,
                       "request_id": g.get("request_id")})
    r.status_code = e.status
    r.headers.update(e.cabeceras)
    return r
