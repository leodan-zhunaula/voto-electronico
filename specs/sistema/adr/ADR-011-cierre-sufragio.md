# ADR-011: Coordinación del cierre del sufragio

- **Estado:** `DRAFT`. Cambia el orden entre `identity` y `ballot` (límite entre servicios): pendiente de aprobación de P8, con revisión de P2, P3 y revisión independiente.
- **Relacionado:** ADR-001, ADR-010, I7, RF-39.

## Problema
`identity` podía marcar `SUFRAGIO_CERRADO` y pedir después los snapshots. Si esa llamada fallaba, `ballot` seguía aceptando votos de una mesa que se mostraba cerrada.

## Decisión propuesta
**El cierre efectivo es el `COMMIT` en `ballot` que inserta `jrv_cerradas`** (`urna_cierre.sql`). Antes de él un voto válido entra; después, un token nuevo recibe `409 SUFRAGIO_CERRADO`. `identity` solo refleja ese hecho.

`POST /jrv/{jrv_id}/cierre-sufragio`:
1. **Transacción 1 (identity):** bloquea la fila de `jrv_estado` (`FOR UPDATE`), comprueba mesa `ABIERTA`, cabinas vacías y sin códigos vigentes, marca `cierre_en_curso = true` y confirma. La mesa sigue `ABIERTA`. Desde aquí no hay habilitaciones ni **primeras** firmas: ambas leen la fila con `FOR SHARE` en su propia transacción y responden 409. Repetir la transacción 1 con el cierre ya en curso es válido.
2. **Sin transacción abierta:** llama a `POST /jrv/{jrv_id}/snapshots`.
3. **ballot:** ejecuta el cierre (commit) y después calcula los snapshots que falten.
4. **Transacción 2 (identity):** solo con `200` o `201` pasa a `SUFRAGIO_CERRADO`, reescribe habilitaciones (N11) y responde. Antes de abrir esta transacción consulta `conteo-control` para saber si hay descuadre; si no responde, no declara la mesa cerrada.

`cierre_en_curso` es un dato interno: no añade estados a los de la sección 11 y no se deshace.

## Reintento de firma (N8) durante el cierre
| Momento | Mismo mensaje ya firmado | Mensaje distinto o sin firmar |
|---|---|---|
| Cierre en curso, `ballot` sin confirmar | 200, misma firma | 409 |
| `ballot` confirmó, falta la transacción 2 | 200, misma firma; `ballot` responde 409 al sufragio nuevo | 409 |
| `SUFRAGIO_CERRADO` | 409 `SUFRAGIO_CERRADO` | 409 `SUFRAGIO_CERRADO` |

Repetir no crea otra credencial, y negarlo dejaría sin voto a quien perdió la respuesta mientras la urna aún lo admite. N8 no cambia: el hash se conserva hasta `SUFRAGIO_CERRADO`.

**Alternativa para P8:** negar todo desde la transacción 1. Es más simple, pero esa persona queda como descuadre.

## Recuperación
| Fallo | Estado | Qué hacer |
|---|---|---|
| identity cae antes de la transacción 1 | Nada cambió | Repetir |
| Cae tras la transacción 1 o ballot no responde | `ABIERTA` con cierre en curso; ballot puede o no haber cerrado | Responder 503 y repetir |
| ballot cae durante el cierre | La transacción se revierte entera: mesa abierta | Repetir |
| ballot cierra y cae antes de los snapshots | Cerrada, sin snapshots | Repetir: calcula los que faltan |
| Se pierde la respuesta o identity cae antes de la transacción 2 | Cerrada en ballot | Repetir: `200` con los mismos snapshots |
| `conteo-control` no responde | Cerrada en ballot, identity sigue en curso | 503 y repetir: así no se pierde el incidente de descuadre |
| ballot responde otro error (`403`, `409`) | identity sigue `ABIERTA` con cierre en curso | No declarar cerrada; 503 e intervención de la mesa técnica |

- Un `503` no se guarda como respuesta de la `Idempotency-Key`: repetir con la misma clave vuelve a ejecutar.
- Dos cierres simultáneos: el `LOCK` los ordena; el `UNIQUE` de `snapshots` evita duplicados y el segundo devuelve los existentes.

## Consecuencias
- Mientras `ballot` no confirme, la mesa no puede declararse cerrada ni reabrir habilitaciones.
- Un voto que llegue con el cierre en curso y antes del commit es válido: la credencial se firmó antes.

## Comprobaciones
`tests/integration/test_cierre_coordinado_pg.py` corta entre las transacciones con las dos bases de referencia: no aparecen credenciales nuevas ni votos tras el commit de `ballot`. No prueba servicios, red ni firma RSA.

## Decisión de P8 (pendiente)
| Opción | Reintento N8 con cierre en curso | Consecuencia |
|---|---|---|
| **A (propuesta)** | El mismo mensaje recibe la misma firma hasta `SUFRAGIO_CERRADO` | Quien perdió la respuesta puede votar antes del cierre efectivo |
| B | Todo se niega desde la transacción 1 | Más simple; esa persona queda como descuadre |

Aprobar este ADR exige además la revisión de P2 y P3 y una revisión independiente.
