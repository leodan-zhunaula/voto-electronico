# Base técnica común

Decisiones N21 a N25 ([registro](CONTRACT_DECISIONS.md)). Aún no hay Compose: lo construye Persona 8 sobre este documento. Los paquetes comunes ya existen y hay una [plantilla de servicio](../../src/backend/plantilla_servicio/README.md).

## Versiones
Python 3.13 · Flask 3.1 · PostgreSQL 16 · Node.js 26 LTS · Next.js 16.5 (último parche). Cada dependencia se fija con su versión exacta (RNF-10).

## Red y proxy
Solo Nginx se publica; los servicios, el frontend y las bases quedan en redes internas.

| Servicio | Puerto interno | Ruta pública |
|---|---|---|
| `electoral` | 5001 | `/svc/electoral/api/v1/` |
| `identity` | 5002 | `/svc/identity/api/v1/` |
| `ballot` | 5003 | `/svc/ballot/api/v1/` |
| `acta` | 5004 | `/svc/acta/api/v1/` |
| `ocr` | 5005 | `/svc/ocr/api/v1/` |
| `reconciliation` | 5006 | `/svc/reconciliation/api/v1/` |
| `results` | 5007 | `/svc/results/api/v1/` |
| `assistant` | 5008 | `/svc/assistant/api/v1/` |

Nginx publica además `/svc/<servicio>/docs` y `/openapi.json` (Swagger), pero no `/health` ni `/metrics` (N26). Cualquier otra ruta va a Next.js. Nginx atiende por **HTTPS** (RNF-02): sin él la cabina no puede cegar el voto. Entre servicios se llama directo, sin pasar por Nginx.

- En `/cabina/*` (identity) y `/urna/*` (ballot) no hay registro de accesos.
- `X-Forwarded-For` se sobrescribe solo en `/cabina/*` hacia `identity`; hacia `ballot` no se envía.
- El registro de errores de Nginx puede incluir la dirección del cliente: hay que comprobarlo en esas rutas ([M-15](../../docs/OBSERVACIONES.md)).

## Variables de entorno
Los valores salen de `.env`, que no se sube.

| Variable | Uso |
|---|---|
| `DATABASE_URL` | Base propia del servicio; ninguna otra |
| `ELECTORAL_URL`, `IDENTITY_URL`, … | Base de otro servicio, sin `/api/v1`: `http://electoral:5001` |
| `NEXT_PUBLIC_ELECTORAL_BASE`, … | Base para el navegador: `/svc/electoral/api/v1` |
| `NEXT_PUBLIC_USE_MOCKS` | `true` para trabajar con `mocks.json` |
| `SEED_PASSWORD` | Clave de los usuarios ficticios, solo desarrollo |
| `SERVICE_SECRET` | Propuesta: secreto del servicio para `POST /auth/servicio` |
| `JWT_KID` | Propuesta: `kid` de la clave pública en uso |
| `JWT_PUBLIC_KEY_FILE`, `JWT_PRIVATE_KEY_FILE` | Propuesta: claves de desarrollo; la privada solo en `identity` |

## Paquetes comunes
**Lo transversal lo provee Persona 8 (N30).** Ningún servicio crea su propia versión; si falta algo, se pide por PR o issue.

| Pieza | Qué resuelve |
|---|---|
| `http_conventions` | Errores, `X-Request-Id`, `Idempotency-Key`, paginación, `/health`, `/metrics`, registros sin datos sensibles y llamadas entre servicios (tiempos de espera, `503`) |
| `auth_middleware` | JWT de usuario y de servicio, roles, ámbito y obtención del token de servicio |
| Infraestructura | Nginx con HTTPS, Compose, bases, ejecutor de migraciones y claves de desarrollo |
| Frontend | Shell, sesión y cliente de API |

Viven en `src/backend/packages/`, cada uno instalable. El Dockerfile de cada servicio usa `src/backend/` como contexto y los instala con `pip`.

## Migraciones
`migrations/NNN_nombre.sql` en cada servicio, en orden. Persona 8 entrega un ejecutor que anota lo aplicado en `schema_migrations`. Una migración fusionada no se edita: se añade otra. El SQL de referencia de `src/backend/db/` es el punto de partida de P2 y P3.

## Datos ficticios
Persona 8 publica los identificadores compartidos (procesos, recintos, mesas, usuarios) en `src/backend/seeds/`. Cada dueño escribe la carga de su propia base con esos identificadores y nunca toca otra.
