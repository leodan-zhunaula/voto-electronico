# Versionado

**Estado:** `DRAFT` · Versión 1.0.0-draft · 2026-12-23

- APIs: `/api/v1`; un cambio incompatible exige nueva versión mayor y plan de migración.
- Schemas y eventos: SemVer. Los schemas son estrictos (`additionalProperties: false`), así que **todo** campo nuevo se publica en `specs/contracts/` antes de emitirlo y los consumidores actualizan primero.
- Estados: `DRAFT` → `IN_REVIEW` → `APPROVED` → `DEPRECATED`.
- Etiqueta `contracts-v1.0.0` solo cuando Persona 8 apruebe.
