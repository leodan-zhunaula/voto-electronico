# Contexto: src/backend/
#   docker build -f plantilla_servicio/Dockerfile -t plantilla-service .
# Al copiarla: cambia CARPETA (p. ej. services/acta-service) y PUERTO (BASE_TECNICA.md).
FROM python:3.13-slim
ARG CARPETA=plantilla_servicio
ARG PUERTO=5000
ENV PUERTO=$PUERTO PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /srv
COPY packages ./packages
COPY ${CARPETA}/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY ${CARPETA}/app ./app
USER nobody
EXPOSE $PUERTO
# Sin registro de accesos (valor por defecto de Gunicorn). Un proceso: las métricas viven en memoria.
# Sin socket de control: nobody no tiene carpeta personal donde crearlo.
CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:$PUERTO --workers 1 --threads 8 --no-control-socket 'app:crear()'"]
