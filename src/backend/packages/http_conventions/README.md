# http_conventions
Responsable: Persona 8. Lo común de HTTP para todos los servicios Flask (N25, N30). Sin lógica de negocio. No crees tu propia versión: si falta algo, pídelo.

## Uso
```python
from flask import Blueprint
from http_conventions import AlmacenPostgres, Cliente, ErrorApi, crear_app, idempotente, paginar, parametros_pagina

app = crear_app("electoral-service", ruta_openapi="openapi.yaml", salud=probar_base)
api = Blueprint("api", __name__)          # rutas del contrato
almacen = AlmacenPostgres(conectar)       # conexión psycopg a TU base

@api.post("/organizaciones")
# aquí va el decorador de autenticación (auth_middleware), que fija g.actor
@idempotente(almacen)
def crear():
    raise ErrorApi(422, detalles=[{"campo": "nombre", "motivo": "repetido"}])

app.register_blueprint(api, url_prefix="/api/v1")
```

| Qué | Comportamiento |
|---|---|
| Errores | `ErrorApi`, 404, 405, 413 y 500 salen con el envelope común |
| `X-Request-Id` | Se conserva o se genera; no existe en `/cabina/*` ni `/urna/*` |
| Registros y `/metrics` | Solo plantilla de ruta, método, estado y tiempo. Nada de cabina ni urna; `sin_registro=[...]` omite otras rutas |
| Rutas propias | `/health`, `/metrics`, `/openapi.json`, `/docs` en la raíz |
| Paginación | `page` ≥ 1, `size` de 1 a 100 (por defecto 20) |
| `Idempotency-Key` | Copia `idempotency_keys.sql` en tu migración. Guarda 2xx y 4xx (no 429 ni 5xx) 24 h; una petición sin respuesta se da por abandonada a los 5 min |
| Llamadas | `Cliente(base, token=...)`: tiempos límite, `503` si la dependencia falla, sin reintentos |

## Al desplegar
Usa Gunicorn **sin** registro de accesos (su valor por defecto). El servidor de desarrollo de Flask registra direcciones y rutas: no lo uses con datos de la simulación.

## Falta
Validación de cuerpos contra los schemas ([M-16](../../../../docs/OBSERVACIONES.md)). La autenticación y el token de servicio van en `auth_middleware`.
