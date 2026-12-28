# acta-service

**Responsable:** Persona 4 · Puerto interno 5004

- Ficha: [`specs/servicios/acta-service/ficha.md`](../../../../specs/servicios/acta-service/ficha.md)
- API: [`specs/servicios/acta-service/openapi.yaml`](../../../../specs/servicios/acta-service/openapi.yaml)

Estructura hexagonal ([guía](../../../../docs/GUIA_MAESTRA.md)): `app/domain/`, `app/application/`, `app/adapters/`, `migrations/`, `tests/`.

Aún no hay código. Lo común (errores, `/health`, registros, idempotencia) lo da [`http_conventions`](../../packages/http_conventions/README.md): no lo reimplementes. No leas ni escribas la base de otro servicio.
