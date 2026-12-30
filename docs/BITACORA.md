# Bitácora

Única bitácora del proyecto. **No se crean otros `.md` para registrar trabajos.**

Cada PR añade **una** entrada arriba de las anteriores, de **6 líneas como máximo**. Lo puntual: enlaza el detalle, no lo copies. Para retomar basta leer las últimas entradas.

```markdown
## AAAA-MM-DD · <tema> · <PR o rama>
- Quién: <persona y agente> · Fase: SDD u ODD
- Hecho: <qué cambió>
- Decidido: <decisión y quién, o "propuesta">
- Probado: <qué, resultado y omitidas>
- Pendiente: <qué falta>
```

Si dos PR chocan aquí, se conservan las dos entradas. Sin claves, datos personales ni nada que relacione a un elector con su voto.

---

## 2026-12-28 · http_conventions · rama `feat/http-conventions`
- Quién: Persona 8 y Claude · Fase: SDD
- Hecho: paquete común de errores, trazas, registros, métricas, paginación, idempotencia, cliente y Swagger ([uso](../src/backend/packages/http_conventions/README.md)).
- Decidido: propuesta: `size` máximo 100 y reserva de idempotencia abandonada a los 5 min.
- Documentos: guía maestra resumida en `GUIA_MAESTRA.md` (se borró el `.docx`), columnas en cada `datos.md` y textos al día.
- Probado: validador; `pytest tests` con PostgreSQL 16, 447 aprobadas y 33 omitidas. Ningún servicio lo usa aún.
- Pendiente: M-16, M-17 ([observaciones](OBSERVACIONES.md)) y `auth_middleware`.

## 2026-12-28 · Correcciones y base técnica · rama `fix/correcciones-base`
- Quién: Persona 8 y Claude · Fase: SDD
- Hecho: CI ejecuta `pytest` con PostgreSQL 16 ([M-01](OBSERVACIONES.md)); `X-Forwarded-For` coherente ([contratos](CONTRACT_CHANGELOG.md)); referencia rota, ficha de P8 y [base técnica](../specs/sistema/BASE_TECNICA.md).
- Decidido (P8): N21 a N30; aprobados API, tipos, errores y auditoría. Revisados los contratos de los 8 servicios: ejemplos de estado, métricas, recinto, Q6 e índice.
- Probado: validador; `pytest tests` con PostgreSQL 16, 391 aprobadas y 33 omitidas; firma ciega cabina ↔ Python y vectores del RFC 9474 (`tools/firma_ciega`).
- Pendiente: revisión de privacidad (P2, P3); ver el CI en GitHub; usuarios en `CODEOWNERS`; que P1 y P6 vean sus ejemplos corregidos.

## 2026-12-26 · Reglas de cabina · rama `docs/guia-aportes-bitacora`
- Quién: Persona 8 y Claude · Fase: SDD
- Hecho: marcas hasta el máximo de cada papeleta, seis papeletas, datos del recinto en el contrato y código de 180 s solo para ingresar ([contratos](CONTRACT_CHANGELOG.md)).
- Decidido (P8): N18 a N20; los nombres de los campos son propuesta.
- Probado: validador; `pytest tests`, 358 aprobadas y 36 omitidas (PostgreSQL y servicios sin implementar).
- Pendiente: revisión de P1, P2 y P3; revisar la selección múltiple ([M-13](OBSERVACIONES.md)); ajustar Figma (Siguiente habilitado, seis papeletas y marcar/desmarcar).

## 2026-12-26 · Aportes y bitácora · PR #2
- Quién: Persona 8 y Claude · Fase: SDD
- Hecho: reglas de aportes y destino de cada registro en `AGENTS.md`; esta bitácora; sin auditoría antigua ni tablas repetidas.
- Decidido (P8): PR abiertos a todos, aprueba P8, una bitácora y ningún archivo de registro aparte.
- Probado: validador; `pytest tests`, 356 aprobadas y 36 omitidas.
- Pendiente: el CI solo ejecuta el validador ([M-01](OBSERVACIONES.md)).

## 2026-12-26 · Urna, cabina e identity · PR #1 (fusionado, `f9960f7`)
- Quién: Persona 8 y Claude · Fase: SDD
- Hecho: auditoría, urna y cierre (ADR-010, ADR-011), firma, códigos, ámbito y validador ([contratos](CONTRACT_CHANGELOG.md)).
- Decidido (P8): N9 a N17 ([registro](../specs/sistema/CONTRACT_DECISIONS.md)).
- Probado: validador; 356 de contrato; 33 de PostgreSQL y 33 omitidas.
- Pendiente: revisiones de P2, P3 e independiente (sin registro en GitHub); ADR-010 `DRAFT`, ADR-011 `IN_REVIEW`.

## 2026-12-28 · auth_middleware · feat/auth-middleware
- Quién: Persona 8 y Claude · Fase: SDD (alto riesgo)
- Hecho: paquete común de JWT, roles, ámbito y token de servicio ([uso](../src/backend/packages/auth_middleware/README.md)); 6 fallos corregidos tras la primera revisión y 5 tras la segunda; [plantilla de servicio](../src/backend/plantilla_servicio/README.md) y `tools/dev_claves.py`.
- Decidido: nada aprobado; `AUTH_CONTRACT` sigue `IN_REVIEW`; `JWT_KID` queda como propuesta.
- Probado: validador; `pytest tests` con PostgreSQL, 549 aprobadas y 33 omitidas; agentes de revisión y de escalada aislada (la segunda revisión halló un salto de ámbito, ya corregido); plantilla con Gunicorn, con y sin token. `docker build` sin probar (Docker Hub bloqueado).
- Pendiente: revisión de Persona 2 y Persona 8; emisión de tokens en identity; [M-18 a M-21](OBSERVACIONES.md).
