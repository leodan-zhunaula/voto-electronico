# Contrato general de API

**Estado:** `APPROVED` (Persona 8) · Versión 1.0.0 · 2026-12-28

## Reglas
- REST, OpenAPI 3.1 por servicio, `servers.url: /api/v1`, rutas relativas. Nunca repetir el prefijo en `paths`.
- Se conservan las rutas de v1.6. Las rutas nuevas llevan `x-estado: PROPUESTA_NUEVA` y requieren aprobación.
- `snake_case` en todo JSON; modelos Python y columnas SQL igual, sin serializadores de conversión.
- Enums en `MAYUSCULAS_CON_GUION`. JSON por defecto; `multipart/form-data` solo para archivos.
- `GET /health`, `/metrics`, `/openapi.json` y `/docs` se sirven en la raíz del servicio, sin prefijo.
- Paginación: `?page=1&size=20` → `{items,page,size,total}`. Sin `DELETE` físico en catálogos.
- Mesa: toda ruta `/jrv/{jrv_id}/...` identifica además el proceso (`?proceso_id=` o `proceso_id` en el cuerpo). Con JWT de usuario debe coincidir con `ambito`.

## Headers
| Header | Regla |
|---|---|
| `Authorization: Bearer` | Rutas protegidas. Nunca hacia `ballot-service` desde la cabina |
| `Idempotency-Key` | UUID en POST de estado, salvo las excepciones de IDEMPOTENCY_CONTRACT (auth, cabina, habilitaciones, urna, snapshots, eventos) |
| `X-Request-Id` | UUID entre servicios. Nunca en `/cabina/*` ni `/urna/*` |

## Exposición (N1, aprobada)
Varios servicios usan los mismos segmentos (`/jrv/...`, `/eventos`, `/procesos/...`), así que un gateway único no puede enrutar solo por `/api/v1/...`. Aprobado por Persona 8 (N1), sin renombrar rutas: cada servicio conserva su contrato y el frontend usa una base por servicio, por ejemplo `/svc/identity/api/v1/...` mediante Nginx (N21, `specs/sistema/BASE_TECNICA.md`). Las URL de recursos dentro de un JSON (`logotipo_url`, `fotografia_url`) son relativas al `servers.url` del servicio dueño y no incluyen `/api/v1`. El consumidor las **concatena** a la base: `/svc/electoral/api/v1` + `/archivos/arc_logo_a`. No usar `new URL(url, base)`: al empezar con `/` descartaría la base. El proxy **no** registra accesos en las rutas de cabina y urna, y hacia `ballot` no reenvía `X-Forwarded-For`. Solo en `/cabina/*` hacia `identity` lo **sobrescribe** con la dirección del cliente, para el límite por origen (N16); `identity` no la registra (`identity-jrv-service/cabina.md`).

CORS: solo el origen del frontend. En el despliegue el proxy termina TLS (RNF-02); la red de datos no se publica.

`GET /metrics` entrega métricas agregadas en cada servicio (RNF-09), solo en la red interna. No mide `/cabina/*` ni `/urna/*` (N26).
