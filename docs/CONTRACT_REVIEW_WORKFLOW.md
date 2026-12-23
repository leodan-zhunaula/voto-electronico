# Cómo cambiar un contrato
1. Rama `contract/<servicio>-<tema>`.
2. Cambiar schema, OpenAPI y ejemplo en el mismo PR.
3. `python tools/validar_contratos.py` sin errores.
4. Describir impacto y consumidores afectados; anotar en `CONTRACT_CHANGELOG.md`.
5. Aprueban el dueño, los consumidores (matriz de dependencias) y Persona 8.
6. Cambios de rutas, ownership o privacidad requieren ADR.
7. Primero se fusiona el contrato y después la implementación.

Pasos y comandos completos en el [README](../README.md). Dueños de cada archivo: [PROPIEDAD_ARCHIVOS](PROPIEDAD_ARCHIVOS.md).

Esto es SDD. La implementación y el refactor siguen ODD ([`odd/README.md`](../odd/README.md)).
