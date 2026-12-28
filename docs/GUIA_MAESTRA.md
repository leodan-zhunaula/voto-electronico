# Guía Maestra (resumen)

Sistema académico de voto electrónico para Ecuador (DAWA, Universidad de Guayaquil): 8 integrantes, 5 semanas. **No es un sistema oficial.** Este resumen orienta; el detalle vigente está en `specs/` y manda sobre este texto.

## Líneas rojas
- Ningún vínculo entre elector y voto: ni en datos, API, registros ni interfaz.
- No se publica una mesa con actas faltantes, firmas sin verificar, baja confianza o descuadres. Nunca se alteran votos.
- La IA lee y alerta; no aprueba.
- Solo datos ficticios. Las actas llevan «MUESTRA ACADÉMICA — SIN VALIDEZ ELECTORAL».

Fuera del alcance: certificación del CNE, voto remoto, proclamación oficial, adjudicación de escaños y biometría. Referencias: Constitución art. 62, Código de la Democracia, instructivo MJRV del CNE 2025 y LOPDP.

## Quién hace qué
| Persona | Servicio o frente | RF | CA principales | Puntos |
|---|---|---|---|---|
| 1 | `electoral` (5001), portal de administración | 01–22, 26, 27 | 01, 13–16 | 11 |
| 2 | `identity-jrv` (5002), estación JRV y cabina | 23, 24, 28–30, 36–39 | 02, 11 | 11 |
| 3 | `ballot` (5003), urna | 31–35, 40–42 | 03–05 | 16 |
| 4 | `acta` (5004), panel de actas y 50 actas de prueba | 25, 43–49 | 06, 08 | 9 |
| 5 | `ocr` (5005); `assistant` (5008) opcional | 50–57 | métricas OCR | 14,5 |
| 6 | `reconciliation` (5006), revisión y auditor | 58–65 | 07, 09 | 9,5 |
| 7 | `results` (5007), tablero público | 66–74 | 10, 12 | 12,5 |
| 8 | Arquitectura, lo común, despliegue y shell Next.js | RNF | humo E2E, 03 | 13,5 |

«Puntos» es el peso de trabajo del reparto. La nota (10 puntos) está en [`CONTEXTO.md`](../specs/CONTEXTO.md).

## Cómo se construye
- Microservicios Python/Flask con REST y OpenAPI, Next.js, PostgreSQL y Docker Compose. Una base por servicio y `db-urna` en red interna; sin claves foráneas entre servicios.
- Estructura de cada servicio (hexagonal): `app/domain/` (reglas puras con pruebas), `app/application/` (casos de uso), `app/adapters/` (rutas, base y llamadas), `migrations/`, `tests/`. Las rutas solo validan y delegan.
- Lo transversal lo entrega Persona 8: [`BASE_TECNICA.md`](../specs/sistema/BASE_TECNICA.md).
- `assistant` va en el perfil `ai`: el sistema arranca sin él.

## Cronograma
| Semana | Objetivo | Se da por cumplido |
|---|---|---|
| 1 | Contratos, base común, Compose y shell con mocks | Los 7 servicios arrancan con `/health` y `/docs` |
| 2 | Catálogos, padrón, firma ciega, urna y cabina; dataset y prototipo OCR | CA-02, 03, 04 |
| 3 | Cierre, snapshot, acta PDF, OCR, conciliación y 3 procesos | CA-01, 05, 06, 07, 13–16 |
| 4 | Outbox, resultados, revisión, métricas OCR y caídas | CA-08 a 12 |
| 5 | Pruebas en arranque limpio, memoria y simulacros de defensa | CA-01 a 16 y matriz completa |

## Escenario de referencia
| Mesa | Padrón | Participan | Lista A | Lista B | Blancos | Nulos | Resultado esperado |
|---|---|---|---|---|---|---|---|
| JRV-001 | 100 | 80 | 45 | 25 | 6 | 4 | Se publica (64,29 % Lista A) |
| JRV-002 | 80 | 60 | 30 (el OCR lee 31) | 20 | 7 | 3 | Bloqueada hasta revisión |
| **Total** | 180 | 140 | 75 | 45 | 13 | 7 | 62,50 % Lista A |

## Dónde está el detalle
| Tema | Archivo |
|---|---|
| Requisitos y criterios | [`REQUISITOS.md`](../specs/REQUISITOS.md) |
| Reglas de trabajo (SDD y ODD) | [`AGENTS.md`](../AGENTS.md) |
| Decisiones N1 en adelante | [`CONTRACT_DECISIONS.md`](../specs/sistema/CONTRACT_DECISIONS.md) |
| Contratos y su estado | [`CONTRACTS_INDEX.md`](../specs/contracts/CONTRACTS_INDEX.md) |
| Rutas, datos y ejemplos | `specs/servicios/<servicio>/` |
| Estados y dependencias | [`ESTADOS.md`](../specs/sistema/ESTADOS.md), [`DEPENDENCY_MATRIX.md`](../specs/sistema/DEPENDENCY_MATRIX.md) |
| Casos de uso y pruebas | [`USE_CASES_AND_TEST_PLAN.md`](USE_CASES_AND_TEST_PLAN.md), [checklist](CONTRACT_REVIEW_CHECKLIST.md) |

La versión ampliada v1.7 (`.docx`) sigue en el historial de Git.
