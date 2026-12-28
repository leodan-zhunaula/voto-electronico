# Plantilla de servicio

Responsable: Persona 8. Punto de partida ejecutable, sin lógica de negocio ni base de datos. Usa [`http_conventions`](../packages/http_conventions/README.md) y [`auth_middleware`](../packages/auth_middleware/README.md).

| Ruta de ejemplo | Acceso |
|---|---|
| `GET /api/v1/ejemplo/publico` | Sin token |
| `GET /api/v1/procesos/{id}/ejemplo` | `ADMIN_ELECTORAL` o `AUDITOR`; llama a `electoral` con token de servicio |
| `GET /health`, `GET /metrics` | Sin token |

## Arrancar en tu máquina
Python 3.13, entorno virtual activado.

```bash
cd src/backend
pip install -r plantilla_servicio/requirements.txt
python ../../tools/dev_claves.py claves          # escribe en ~/.dawa-dev, fuera del repositorio
set -a; . ~/.dawa-dev/dev.env; set +a
cd plantilla_servicio && gunicorn --bind 127.0.0.1:5000 'app:crear()'
```

En otra terminal:

```bash
TOKEN=$(python tools/dev_claves.py token --rol ADMIN_ELECTORAL)   # desde la raíz del repositorio
curl -i http://127.0.0.1:5000/api/v1/ejemplo/publico
curl -i http://127.0.0.1:5000/api/v1/procesos/demo/ejemplo                                   # 401
curl -i -H "Authorization: Bearer $TOKEN" http://127.0.0.1:5000/api/v1/procesos/demo/ejemplo  # 503
```

El último responde 503 porque no hay `identity` ni `electoral` escuchando; con ambos arriba responde lo de `electoral`. Gunicorn no corre en Windows: usa WSL o Docker.

## Copiarla a tu servicio
1. Copia `app/`, `requirements.txt` y `Dockerfile` a `services/<tu-servicio>/`.
2. Cambia `NOMBRE` en `app/__init__.py`: `electoral` solo admite a los servicios de su `x-servicios`.
3. Cambia las rutas de `app/adapters/rutas.py` por las de tu `openapi.yaml`. Quita la llamada a `electoral` si no la necesitas.
4. Instala y construye desde `src/backend/`:

```bash
pip install -r services/<tu-servicio>/requirements.txt
docker build -f services/<tu-servicio>/Dockerfile --build-arg CARPETA=services/<tu-servicio> --build-arg PUERTO=<tu puerto> .
```

Para ejecutar la imagen pasa las variables con `-e` y monta solo la clave **pública**; la privada es de `identity`.

`electoral-service` no se llama a sí mismo: quita esa llamada. Para el token de `identity`, ver M-20 en [observaciones](../../../docs/OBSERVACIONES.md).

`/openapi.json` y `/docs` no vienen activados: `specs/` queda fuera del contexto Docker (M-21).
