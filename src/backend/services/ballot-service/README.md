# ballot-service

**Responsable:** Persona 3 · Puerto interno 5003

- Ficha: [`specs/servicios/ballot-service/ficha.md`](../../../../specs/servicios/ballot-service/ficha.md)
- API: [`specs/servicios/ballot-service/openapi.yaml`](../../../../specs/servicios/ballot-service/openapi.yaml)

Estructura hexagonal ([guía](../../../../docs/GUIA_MAESTRA.md)): `app/domain/`, `app/application/`, `app/adapters/`, `migrations/`, `tests/`.

Aún no hay código. Lo común (errores, `/health`, registros, idempotencia) lo da [`http_conventions`](../../packages/http_conventions/README.md): no lo reimplementes. No leas ni escribas la base de otro servicio.
