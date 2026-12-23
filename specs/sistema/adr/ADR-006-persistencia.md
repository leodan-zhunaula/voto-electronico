# ADR-006: Persistencia aislada

- **Estado:** `IN_REVIEW`
- **Contexto:** Sin bases compartidas.
- **Decisión:** Una base y un usuario por servicio; `db-urna` en red `internal`.
- **Consecuencias:** Integración solo por API o eventos.
