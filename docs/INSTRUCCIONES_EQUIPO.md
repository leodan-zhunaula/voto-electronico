# Instrucciones para cada responsable

Cada persona tiene [su carpeta](EQUIPO.md) y todos leen la [Guía Maestra](GUIA_MAESTRA.md). Lo de cada servicio es borrador: propongan cambios.

## Qué leer (en este orden)
1. `specs/CONTEXTO.md`, `specs/sistema/RESPONSABILIDADES.md`, `specs/sistema/CONTRACT_DECISIONS.md` y `BASE_TECNICA.md`.
2. El `README.md`, la `ficha.md` y el `openapi.yaml` de tu carpeta.
3. `specs/sistema/DEPENDENCY_MATRIX.md`, `ESTADOS.md` y lo común en `specs/contracts/`.
4. Tus RF y CA en `specs/REQUISITOS.md`.

## Qué revisar y completar
- **Endpoints:** ¿cubren tus RF? ¿Sobra o falta alguno?
- **Schemas:** campos, tipos, obligatorios y valores permitidos. Son propuestas nuestras.
- **Ejemplos:** cambia los valores de relleno (`demo-…`) por datos ficticios realistas y añade casos de error.
- **Estados, reglas y errores:** condiciones de cada transición y código de error.
- **Dependencias:** ¿lo que recibes de otros te alcanza? ¿Qué haces si no responden?
- **Datos:** modelo y restricciones de tu base.
- **Pruebas:** cómo vas a demostrar cada CA.

## Qué entregar
1. Ficha actualizada, con las preguntas respondidas.
2. OpenAPI, schemas y ejemplos de tu servicio.
3. Modelo de datos en `datos.md`.
4. Lista de cambios pedidos a otros o a la base: qué, por qué y a quién afecta.
5. Plan de pruebas de tus RF y CA.

En fase 1 se puede implementar a la vez que se ajusta la especificación ([`AGENTS.md`](../AGENTS.md#dos-fases)). Lo común no se reimplementa: se usan los paquetes de `src/backend/packages/`.

## Paquetes comunes
| Paquete | Para qué | Uso |
|---|---|---|
| `http_conventions` | App Flask, errores, paginación, idempotencia y llamadas entre servicios | [README](../src/backend/packages/http_conventions/README.md) |
| `auth_middleware` | JWT, roles, ámbito y token de servicio | [README](../src/backend/packages/auth_middleware/README.md) |

Para arrancar tu servicio, copia la [plantilla](../src/backend/plantilla_servicio/README.md): trae app, `Dockerfile` y tokens de prueba locales.

Ojo: tu servicio debe filtrar sus listados por ámbito y llamar a `exigir_ambito` en los recursos por `{id}`.

## Se acepta cuando
- `python tools/validar_contratos.py` pasa.
- No cambias límites de dominio ni las decisiones aprobadas (D1–D9 y N1 en adelante) sin un ADR.
- Tus consumidores (matriz de dependencias) dieron su visto bueno.
- No quedan preguntas propias sin respuesta o sin fecha.

## Cómo proponer cambios
Un PR por servicio ([flujo](CONTRACT_REVIEW_WORKFLOW.md)). No edites contratos comunes: pídelo a Persona 8.

## Por dónde empezar
| Persona | Ficha | Primero | Lo revisan |
|---|---|---|---|
| 1 | electoral-service | Schema de papeletas (lo esperan P2, P3, P4, P6) | P2, P3, P4 |
| 2 | identity-jrv-service | Login, tokens de servicio, clave pública | P3 |
| 3 | ballot-service | Snapshot y prueba de firma ciega | P2, P4, P6 |
| 4 | acta-service | Plantilla, layout.json y firmas | P5, P6 |
| 5 | ocr-service (+assistant) | Lectura y evaluación de la IA | P4, P6 |
| 6 | reconciliation-service | Cotejo, verificación y evento | P7, P2 |
| 7 | results-service | Consumo del evento y vistas públicas | P6 |
