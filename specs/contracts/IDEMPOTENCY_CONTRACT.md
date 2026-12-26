# Idempotencia

**Estado:** `IN_REVIEW` · Versión 1.0.0-draft · 2026-12-23

## General
- `Idempotency-Key` (UUID). Misma clave y payload: misma respuesta sin repetir efectos. Payload distinto: `409`. Petición simultánea en curso: `409`.
- Ámbito `(servicio, ruta, actor, clave)`; retención 24 h; tabla `idempotency_keys` en cada base que la use.
- Un `5xx` no queda guardado como respuesta: la reserva se libera y repetir vuelve a ejecutar.
- La unicidad de dominio (restricciones `UNIQUE`) es la garantía; la clave HTTP solo cubre reintentos.

## Excepciones
| Ruta | Por qué | Protección |
|---|---|---|
| `/auth/*` | No guardar tokens | Límite de intentos |
| `/cabina/sesiones` | Es de solo lectura | No consume el código |
| `/cabina/firmas` | No guardar firmas ni mensajes | Una credencial por habilitación; el mismo mensaje devuelve la misma firma (N8) |
| `/jrv/{id}/habilitaciones` | La respuesta guardada uniría `elector_ref` y hora | `UNIQUE(proceso_id, elector_ref)`; si venció sin firma, se regenera el código en la misma fila; mientras esté vigente, `409` |
| `/urna/sufragios` | Anonimato (D2) | `hash_token` + huella |
| `/jrv/{id}/snapshots` | La urna no tiene tabla de claves | Repetir devuelve los mismos snapshots |
| `POST /eventos` | Tiene clave de dominio | `(proceso_id, jrv_id, version)` |

## Respuesta perdida de la firma (N8, aprobada)
El enunciado exige recuperar sin invalidar la emisión (sec. 6, RF-37). `identity` guarda `SHA-256(mensaje_cegado)` en la habilitación hasta el cierre del sufragio. Si llega el mismo mensaje, vuelve a firmar y obtiene la misma firma; otro mensaje responde `409`. Dos solicitudes simultáneas sobre una habilitación se serializan con `FOR UPDATE` en su fila: solo una emite la primera firma. El hash es de los bytes del mensaje. Durante el cierre en curso se sigue atendiendo el mismo mensaje (propuesta de ADR-011). El mensaje cegado es aleatorio y no permite enlazar con el token canjeado. Es una excepción a la regla de la v1.6 que prohíbe guardar datos cegados. Si la cabina pierde el token o el factor de cegado, no se emite otra: se registra un incidente.

## Sufragio (D2, D3)
Sin `Idempotency-Key`. Referencia SQL: `src/backend/db/urna_schema.sql` y `src/backend/db/urna_cierre.sql`.

En **una** transacción `READ COMMITTED`:
1. `LOCK TABLE credenciales_canjeadas, papeletas, votos IN ROW EXCLUSIVE MODE` (antes de comprobar el cierre; evita que un voto entre después del snapshot).
2. Verificar la firma con la clave de la mesa y validar las reglas (ADR-010 §8): exactamente una entrada por cada papeleta de la mesa, sin repetidas ni ajenas, y marcas dentro de `min`/`max`. Si no, `422 REGLA_NEGOCIO` sin guardar nada ni consumir la credencial.
3. `hash_token = SHA-256(token en bytes)`; `huella = HMAC-SHA256(key=token, msg=JSON canónico de papeletas ordenadas por papeleta_id, con selecciones ordenadas)`.
4. Mesa abierta: token nuevo → insertar la credencial, una fila en `papeletas` por papeleta y una en `votos` por marca válida, `201`. Mismo token y huella → `200`. Huella distinta → `409 CREDENCIAL_CANJEADA`.
5. Mesa cerrada: token ya canjeado → `200` sin comparar contenido; token desconocido → `409 SUFRAGIO_CERRADO`.

**Lecturas de la urna** (`conteo-control`, cálculo de snapshots): transacción `READ COMMITTED` y, antes de leer, `LOCK TABLE credenciales_canjeadas, papeletas, votos IN ACCESS SHARE MODE`. El cierre de **otra** mesa usa `TRUNCATE`, que no es MVCC: una lectura con una foto anterior ve las tablas vacías, y un snapshot calculado así queda mal y es inmutable.

El cierre efectivo de la mesa es el `COMMIT` que inserta `jrv_cerradas` (ADR-011, propuesto). `identity` no la declara cerrada antes.

Dos envíos simultáneos del mismo token: el segundo choca con la clave primaria, revierte y repite desde el paso 1.

Riesgo residual: quien tenga el token y acceso a la base antes del cierre puede comprobar una papeleta candidata.
