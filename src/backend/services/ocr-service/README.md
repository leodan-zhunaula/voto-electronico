# ocr-service

**Responsable:** Persona 5 · Puerto interno 5005

- Ficha: [`specs/servicios/ocr-service/ficha.md`](../../../../specs/servicios/ocr-service/ficha.md)
- API: [`specs/servicios/ocr-service/openapi.yaml`](../../../../specs/servicios/ocr-service/openapi.yaml)

Estructura hexagonal ([guía](../../../../docs/GUIA_MAESTRA.md)): `app/domain/`, `app/application/`, `app/adapters/`, `migrations/`, `tests/`.

Aún no hay código. Lo común (errores, `/health`, registros, idempotencia) lo da [`http_conventions`](../../packages/http_conventions/README.md): no lo reimplementes. No leas ni escribas la base de otro servicio.
