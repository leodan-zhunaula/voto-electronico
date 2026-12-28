# reconciliation-service

**Responsable:** Persona 6 · Puerto interno 5006

- Ficha: [`specs/servicios/reconciliation-service/ficha.md`](../../../../specs/servicios/reconciliation-service/ficha.md)
- API: [`specs/servicios/reconciliation-service/openapi.yaml`](../../../../specs/servicios/reconciliation-service/openapi.yaml)

Estructura hexagonal ([guía](../../../../docs/GUIA_MAESTRA.md)): `app/domain/`, `app/application/`, `app/adapters/`, `migrations/`, `tests/`.

Aún no hay código. Lo común (errores, `/health`, registros, idempotencia) lo da [`http_conventions`](../../packages/http_conventions/README.md): no lo reimplementes. No leas ni escribas la base de otro servicio.
