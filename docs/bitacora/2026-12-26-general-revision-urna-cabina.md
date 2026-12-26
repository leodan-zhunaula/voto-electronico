# Revisión de la urna, papeletas, cabina e identity
- **Fecha, autor y agente:** 2026-12-26 · Persona 8 · Claude
- **PR o rama:** PR #1, `revision/urna-papeletas-cabina`, fusionado por Persona 8 el 2026-12-26 (`f9960f7`)
- **Fase:** SDD
- **Cambios:** auditoría de contratos; urna (ADR-010) y cierre coordinado (ADR-011); firma, códigos y ámbito por rol en identity; validador y pruebas. Detalle en [`../CONTRACT_CHANGELOG.md`](../CONTRACT_CHANGELOG.md).
- **Decisiones:** N9 a N17, de Persona 8, en [`../../specs/sistema/CONTRACT_DECISIONS.md`](../../specs/sistema/CONTRACT_DECISIONS.md). Aportes y registro de agentes: en `AGENTS.md`.
- **Pruebas:** validador; `tests/contract` 356 aprobadas; integración con PostgreSQL 16 desechable, 33 aprobadas y 33 omitidas (sin servicios). El CI solo ejecuta el validador.
- **Pendiente:** el PR #1 se fusionó sin revisiones registradas en GitHub; siguen pendientes las de P2, P3 y la independiente (ADR-011 en `IN_REVIEW`); ADR-010 en `DRAFT`; [`../MEJORAS.md`](../MEJORAS.md).
