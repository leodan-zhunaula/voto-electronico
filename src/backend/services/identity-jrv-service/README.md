# identity-jrv-service

**Responsable:** Persona 2 · Puerto interno 5002

- Ficha: [`specs/servicios/identity-jrv-service/ficha.md`](../../../../specs/servicios/identity-jrv-service/ficha.md)
- API: [`specs/servicios/identity-jrv-service/openapi.yaml`](../../../../specs/servicios/identity-jrv-service/openapi.yaml)

Estructura hexagonal ([guía](../../../../docs/GUIA_MAESTRA.md)): `app/domain/`, `app/application/`, `app/adapters/`, `migrations/`, `tests/`.

Aún no hay código. Lo común (errores, `/health`, registros, idempotencia) lo da [`http_conventions`](../../packages/http_conventions/README.md): no lo reimplementes. No leas ni escribas la base de otro servicio.
