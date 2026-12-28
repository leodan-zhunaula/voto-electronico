# electoral-service

**Responsable:** Persona 1 · Puerto interno 5001

- Ficha: [`specs/servicios/electoral-service/ficha.md`](../../../../specs/servicios/electoral-service/ficha.md)
- API: [`specs/servicios/electoral-service/openapi.yaml`](../../../../specs/servicios/electoral-service/openapi.yaml)

Estructura hexagonal ([guía](../../../../docs/GUIA_MAESTRA.md)): `app/domain/`, `app/application/`, `app/adapters/`, `migrations/`, `tests/`.

Aún no hay código. Lo común (errores, `/health`, registros, idempotencia) lo da [`http_conventions`](../../packages/http_conventions/README.md): no lo reimplementes. No leas ni escribas la base de otro servicio.
