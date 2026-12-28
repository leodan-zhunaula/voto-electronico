# Ficha Persona 8 — Arquitectura e integración

**Estado:** `DRAFT`

## Propios
specs/contracts/ transversales, ADR, packages/ (auth_middleware, http_conventions), docker-compose.yml, db/init.sql, .env.example, seeds, shell Next.js y proxy, revisión de PR, sección Secreto del Voto de la memoria.

Sin lógica de negocio ni tablas de otros.

## Siguiente, en orden
- [ ] Recoger los PR de cada responsable y resolver incompatibilidades
- [x] Subir la base al repositorio y activar el validador en CI
- [ ] docker-compose, db/init.sql (6 bases + db-urna internal) y .env.example
- [x] packages/http_conventions: envelope de error, X-Request-Id, Idempotency-Key, /health, /metrics y cliente entre servicios
- [ ] packages/auth_middleware: validación JWT y tokens de servicio
- [ ] Script de claves y JWT de desarrollo (fuera de git)
- [ ] Shell Next.js con mocks.json
- [ ] Prueba de humo E2E y CA-03
- [ ] Etiquetar contracts-v1.0.0 tras las firmas

## Trazabilidad
RNF-01, 02, 04, 05, 08..10; humo E2E.
