# ADR-001: Secreto del voto

- **Estado:** `IN_REVIEW`
- **Contexto:** El vínculo elector–voto es una línea roja.
- **Decisión:** No existe identidad en la urna; claves de firma por mesa; reescritura de tablas al cierre; sin horas ni registros correlacionables.
- **Consecuencias:** Riesgos residuales declarados: administrador de base durante la votación, WAL y respaldos, red del servidor, mesas con muy pocos votantes o resultado unánime. No se afirma anonimato absoluto.
