# results-service

**Responsable:** Persona 7 · Puerto interno 5007

- Ficha: [`specs/servicios/results-service/ficha.md`](../../../../specs/servicios/results-service/ficha.md)
- API: [`specs/servicios/results-service/openapi.yaml`](../../../../specs/servicios/results-service/openapi.yaml)

Estructura hexagonal ([guía](../../../../docs/GUIA_MAESTRA.md)): `app/domain/`, `app/application/`, `app/adapters/`, `migrations/`, `tests/`.

Aún no hay código. Lo común (errores, `/health`, registros, idempotencia) lo da [`http_conventions`](../../packages/http_conventions/README.md): no lo reimplementes. No leas ni escribas la base de otro servicio.
