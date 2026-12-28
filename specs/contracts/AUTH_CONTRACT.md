# Autenticación y autorización

**Estado:** `IN_REVIEW` · Versión 1.0.0-draft · 2026-12-23

## JWT (D9)
- RS256 obligatorio; rechazar `none` y cualquier otro `alg`.
- `iss = identity-jrv-service`, `aud = dawa-api`, vigencia 1800 s, tolerancia 30 s, `jti` UUID.
- Cabecera `kid`. Clave pública montada por volumen; la privada solo en `identity-jrv-service`. Sin JWKS ni revocación en v1 (límite declarado). Sin renovación: al expirar se vuelve a iniciar sesión.
- Login con límite de intentos (`429`).

## Ámbito por rol (N3, aprobada)
| Rol | `ambito` obligatorio |
|---|---|
| ADMIN_ELECTORAL | ninguno `{}` |
| AUDITOR | opcional `proceso_id` |
| REVISOR | `proceso_id` |
| COORDINADOR_RECINTO | `proceso_id`, `recinto_id` |
| PRESIDENTE_JRV, SECRETARIO_JRV, VOCAL_JRV, DELEGADO | `proceso_id`, `recinto_id`, `jrv_id` |

No se admiten otras claves de ámbito (N17, aprobada por P8).

## Qué valida el schema y qué el middleware
| Comprobación | Quién | Si falla |
|---|---|---|
| Claims presentes y sin extras, `iss`, `aud`, `tipo_token`, `rol`, formato de ids | `jwt-usuario` / `jwt-servicio` | 401 |
| Ámbito obligatorio y claves permitidas por rol | `jwt-usuario` | 401 |
| Firma, `alg` RS256, `kid` conocido | middleware | 401 |
| `exp` vigente, `iat` no futuro, `exp - iat` ≤ 1800 s (tolerancia 30 s) | middleware | 401 |
| `tipo_token` y rol o servicio admitidos por la ruta (`x-roles`, `x-servicios`) | middleware | 403 |
| Cada clave presente en `ambito` coincide con el recurso | middleware y servicio | 403 |
| COORDINADOR_RECINTO: la mesa del recurso pertenece a su recinto | servicio | 403 |
| Recurso sin `jrv_id` en la ruta (p. ej. `/constancias/{elector_ref}`): la mesa del dato coincide | servicio | 403 |
| AUDITOR con `proceso_id` solo lee ese proceso | servicio | 403 |
| El REVISOR no operó el acta | servicio | 403 |

El middleware valida los claims contra el schema **después** de verificar la firma.

## Entre servicios (D6)
`POST /auth/servicio` con nombre y secreto de `.env` entrega un JWT con `sub: svc:<nombre>` y `tipo_token: SERVICIO`, sin rol ni datos de persona. Cada ruta declara `x-roles` y `x-servicios`. El middleware rechaza un token de servicio en rutas de usuario y viceversa. Los roles siguen siendo los ocho de v1.6.

## Claves de firma ciega (D4)
- Un par RSA por `(proceso_id, jrv_id)`, **distinto** del par de JWT. Reutilizarlo permitiría firmar a ciegas un JWT de administrador.
- `identity-jrv-service` custodia la privada y firma; `ballot-service` obtiene solo la pública (`GET /jrv/{jrv_id}/clave-publica`).
- Esquema propuesto: RSABSSA-SHA384-PSS-Deterministic (RFC 9474), RSA 2048, mensaje = token aleatorio de 32 bytes. En el navegador se puede evaluar `@cloudflare/blindrsa-ts`; en Python la firma es la operación RSA privada sobre el mensaje cegado, validando su rango. Prototipo en `tools/firma_ciega/`: la librería con Node 26 y la referencia en Python se entienden y la firma coincide con los vectores del RFC. Persona 3 lo confirma y falta probarlo en el navegador de la cabina. La cabina **necesita HTTPS**: fuera de `localhost`, el navegador no ofrece `crypto.subtle` por HTTP.

## Cabina (sin JWT)
`codigo_cabina` → `POST /cabina/sesiones` (mesa, clave pública y papeletas) → cegar en el navegador → `POST /cabina/firmas` → descegar → votar → `POST /urna/sufragios`. Todo hasta descegar ocurre al ingresar el código; votar no tiene límite de tiempo (N19). `ballot-service` no recibe `sub`, identidad ni código de cabina.
