# Casos de uso críticos y plan de pruebas

**Estado:** `DRAFT` · Basado en `e33ba0b`. «—» = el caso no produce ese código.

## Dependencias
```mermaid
flowchart LR
  cabina --> identity
  cabina --> ballot
  cabina --> electoral
  identity <--> ballot
  ballot --> electoral
  acta --> ballot
  acta --> identity
  ocr --> acta
  reconciliation --> ballot & acta & ocr & identity & electoral
  reconciliation -- outbox --> results
```

## UC-01 Habilitar elector
- **Antes:** la instalación carga `mesas_config` en ballot (N10); si falla, 503 y la mesa no abre.
- **Actor:** miembro de JRV. **Ruta:** `POST /jrv/{jrv_id}/habilitaciones`. **Depende de:** base de identity.
- **Pre:** mesa `ABIERTA`, elector del padrón de esa mesa.
- **Flujo:** el votante presenta su documento → el miembro lo busca y valida → el votante firma en la mesa (en papel; no se guarda en el sistema) → el servicio valida rol, ámbito y elector e inserta `UNIQUE(proceso_id, elector_ref)` → entrega un código con 180 s para ingresarlo. Si vence, se genera otro.
- **Errores:** 400 cuerpo inválido · 401 · 403 ámbito · 404 elector no encontrado · 409 código vigente, ya firmado o mesa cerrada o cerrando · 422 no elegible · 503 base no disponible.
- **Post:** una sola fila por elector. Con dos peticiones simultáneas, una gana y la otra recibe 409.
- **Trazabilidad:** RF-30, RF-31 · CA-02.

## UC-02 Firma ciega y consumo del código
- **Actor:** cabina. **Rutas:** `POST /cabina/sesiones`, `POST /cabina/firmas`. **Depende de:** electoral (papeletas).
- **Pre:** código vigente.
- **Imágenes:** con la sesión válida la cabina carga logotipos y fotos de `electoral` (N9).
- **Cuándo:** todo el flujo ocurre al ingresar el código, antes de mostrar papeletas; después no hay límite de tiempo (N19).
- **Flujo:** sesión (no consume) → cegar token en el navegador → firmar → `expira_en = NULL`, guardar `SHA-256(mensaje_cegado)` → descegar.
- **Errores:** 400 · 401/403 — (sin JWT) · 404 código inexistente (solo `/sesiones`) · 409 código no vigente, usado con otro mensaje o mesa cerrada · 422 regla · 429 · 503 (`/sesiones`).
- **Post:** `FIRMADA`. El mismo mensaje devuelve la misma firma (N8). Token perdido → incidente, sin reemisión.
- **Trazabilidad:** RF-31, RF-37 · CA-02, CA-03.

## UC-03 Emitir voto anónimo
- **Actor:** cabina. **Ruta:** `POST /urna/sufragios`. **Depende de:** clave pública (identity) y papeletas (electoral).
- **Pre:** firma válida, mesa abierta.
- **Flujo:** pasos 1–5 de `IDEMPOTENCY_CONTRACT.md`, en una transacción.
- **Reglas (ADR-010 §8):** cada papeleta se clasifica por separado y tiene botones **Nulo** y **Blanco**; la cabina admite una sola marca (N18) y envía `VALIDO` con ella, `BLANCO` sin marca y `NULO` solo con su botón. `ballot` responde 422 ante papeletas repetidas, faltantes o ajenas, `VALIDO` fuera de límites u opciones ajenas; no guarda ni consume la credencial.
- **Respuestas:** 201 nuevo · 200 reintento idéntico · 400 · 401 — · 403 `FIRMA_INVALIDA` · 404 — · 409 `CREDENCIAL_CANJEADA` o `SUFRAGIO_CERRADO` · 422 · 503.
- **Post:** todas las papeletas o ninguna. Tras el cierre, un token ya canjeado responde 200 sin comparar.
- **Trazabilidad:** RF-33 a 35 · CA-03, CA-04.

## UC-04 Cerrar sufragio y congelar conteo
- **Actor:** presidente. **Rutas:** `POST /jrv/{jrv_id}/cierre-sufragio` → `POST /jrv/{jrv_id}/snapshots`.
- **Pre:** sin códigos vigentes, cabinas vacías confirmadas (N6).
- **Privacidad:** identity reescribe habilitaciones y no guarda la hora de firma (N11).
- **Flujo (ADR-011, N15):** identity marca cierre en curso → ballot bloquea, marca cerrada y reescribe (ADR-010; aquí está el cierre efectivo) → snapshot `sha256:` sobre JSON canónico → identity pasa a `SUFRAGIO_CERRADO`.
- **Errores:** 400 · 401 · 403 · 404 · 409 códigos vigentes o estado · 422 — · 503 ballot caído.
- **Post:** mesa `SUFRAGIO_CERRADO` solo tras confirmar ballot; con snapshot, `ESCRUTADA`. Ante 503 la mesa sigue `ABIERTA` sin aceptar habilitaciones ni primeras firmas (el reintento N8 sí), y se repite. Credencial firmada sin canje → incidente `DESCUADRE_PARTICIPACION`.
- **Trazabilidad:** RF-39 a 42 · CA-05, CA-11.

## UC-05 Acta, OCR, conciliación y revisión
- **Actores:** presidente o secretario (operador), revisor.
- **Rutas:** `POST /actas` → `/actas/{id}/archivos` → `/actas/{id}/firmas` → `POST /lecturas` (202) → `GET /lecturas/{id}` → `POST /conciliaciones` → `/revisiones/{id}/resoluciones` → `/conciliaciones/{id}/verificacion-firmas`.
- **Pre:** snapshot disponible, lectura `COMPLETADA`.
- **Errores:** 400 · 401 · 403 rol, ámbito o revisor que es operador del acta · 404 · 409 estado inválido · 413/415 archivo · 422 · 503.
- **Post:** `CONCILIADA` solo con cifras iguales, páginas completas, firmas verificadas y revisor distinto del operador. «Operador» es quien cargó el acta, creó la conciliación o la corrigió: no puede revisarla ni aprobarla (403 `AMBITO_NO_AUTORIZADO`). La IA nunca aprueba; los votos no se editan.
- **Trazabilidad:** RF-43 a 63 · CA-06 a CA-09.

## UC-06 Cierre definitivo y publicación
- **Actor:** presidente; servicio reconciliation. **Rutas:** `POST /jrv/{jrv_id}/cierre-definitivo`, `POST /eventos`.
- **Pre:** todo `CONCILIADA`, documentos y firmas completos, cero incidencias y revisiones.
- **Versiones:** un reenvío idéntico de una versión ya aplicada responde 200 aunque esté reemplazada; una versión menor nunca aplicada, 409 `VERSION_OBSOLETA`, y el outbox la descarta (N12).
- **Flujo:** verificar dependencias → cierre + outbox → entregar → results suma una vez.
- **Errores:** 400 · 401 · 403 · 404 — · 409 `CIERRE_BLOQUEADO` o contenido distinto · 422 evento inválido · 503 dependencia caída (no se cierra).
- **Post:** `CERRADA_DEFINITIVA` → `PUBLICADA`. Reenvío idéntico: 200 `duplicado: true`.
- **Trazabilidad:** RF-64 a 67, RF-74 · CA-09, CA-10.

## Plan de pruebas
Orden: contrato (ya ejecutable) → urna → integración por caso.

| ID | Prueba | Esperado | CA |
|---|---|---|---|
| T-C1 | Ejemplos y mocks cumplen su schema; `snake_case`; envelope | Sin errores | RNF-10 |
| T-01 | Dos habilitaciones simultáneas | 201 y 409, una fila | CA-02 |
| T-02 | Inspección de BD y logs tras votar y tras un duplicado | Sin vínculo ni `hash_token` en logs | CA-03 |
| T-03 | Mismo token y payload | 201, luego 200; sin filas nuevas | CA-04 |
| T-04 | Mismo token, otro payload, mesa abierta / cerrada | 409 / 200 sin cambios | CA-04 |
| T-05 | Voto durante el cierre; snapshot recalculado | Entra antes o 409; hash igual | CA-05 |
| T-06 | Multiselección | `validos` ≠ `marcas_validas` correctos | CA-05 |
| T-07 | Escrutinio con mesa abierta | 404 | CA-11 |
| T-08 | Operador del acta (con rol REVISOR) revisa, resuelve o verifica firmas | 403 `AMBITO_NO_AUTORIZADO`, sin cambios | CA-09 |
| T-09 | Cierre con discrepancia | 409 `CIERRE_BLOQUEADO` | CA-07, CA-09 |
| T-10 | Evento reenviado y reinicio | Total 140, sin duplicar | CA-10 |
| T-11 | Cada dependencia caída | 503 y ningún estado de aprobación | RNF-08 |
| T-12 | Papeleta repetida, faltante o ajena a la mesa | 422, sin filas; el reintento corregido da 201 | CA-03 |
| T-13 | `VALIDO` con 2 marcas (máximo 1) o 4 (máximo 3); opción ajena | 422, sin filas | CA-05 |
| T-14 | Cabina: pasar sin marcar; marcar una; marcar otra después; botón Nulo | `BLANCO` indicado en el resumen; `VALIDO`; `VALIDO` solo con la última; `NULO` | CA-05 |
| T-15 | Fallo al guardar la tercera papeleta | Ninguna fila ni credencial canjeada | CA-03 |
| T-16 | Tablas tras el cierre (opción B) | Nada agrupa las marcas de una papeleta; permisos intactos | CA-03 |
| T-17 | Invariantes por papeleta antes del snapshot | Se cumplen; si no, sin snapshot e incidente | CA-05 |

## Escenario de referencia: seccionales con CPCCS (datos ficticios)
| `papeleta_id` | Dignidad | Mín. | Máx. |
|---|---|---|---|
| `pap_alcaldia` | Alcaldía | 1 | 1 |
| `pap_prefectura` | Prefectura (binomio) | 1 | 1 |
| `pap_concejalia` | Concejalía (lista cerrada) | 1 | 1 |
| `pap_cpccs_mujeres` | CPCCS mujeres | 1 | 1 |
| `pap_cpccs_hombres` | CPCCS hombres | 1 | 1 |
| `pap_cpccs_pueblos` | CPCCS pueblos y nacionalidades | 1 | 1 |

Se muestran en ese orden; ejemplo en `papeletas-seccional-cpccs-jrv011.json`. `min` y `max` cuentan para un voto `VALIDO`; las seis admiten blanco y nulo. Presidencia y asambleístas pertenecen a las generales, en papeletas separadas. El número de papeletas es configurable: nada en el código debe asumir seis.

La multiselección (RF-11, RF-22, CA-01) sigue en los contratos de `electoral`, `ballot` y `results`, y se prueba por API; la cabina no la ofrece (N18, [M-13](MEJORAS.md)).

## Escenario: elecciones generales (datos ficticios)
Presidencia (`pap_pres`, máx. 1) y asambleístas (`pap_asamb`, `LISTA_CERRADA`, máx. 1) son papeletas separadas. Es el que usan los ejemplos de los contratos; `resultados-multiseleccion.json` ilustra el CPCCS en un proceso distinto (`7a1d4c52-…`, mesas `JRV-101` y `JRV-102`), con su configuración en `papeletas-cpccs-jrv101.json`; es un caso de contrato, no de cabina.

| ID | Prueba | Esperado | CA |
|---|---|---|---|
| T-18 | Marcar nulo asambleístas y votar válido o blanco en las demás | Cada papeleta se cuenta con su propia clasificación | CA-05 |
| T-19 | Constancia con habilitación firmada, sea cual sea el voto | `participo: true` | CA-02 |
| T-20 | Botones Nulo y Blanco, marcas y Atrás | El estado es excluyente y se conserva al volver | CA-04 |
| T-21 | Resumen antes de enviar y salida de cabina | Nada se envía sin confirmar; no quedan datos en el navegador | CA-04 |
| T-22 | Imágenes: sesión válida e inválida; `archivo_id` inexistente | Con código inválido la cabina no las pide; inexistente 404 | CA-04 |
| T-23 | `urna-vacia` con electoral o identity caídos, y repetido | 503 sin abrir; una sola fila en `mesas_config` | RNF-08 |
| T-24 | Habilitaciones tras el cierre | Sin hora de firma ni orden de firmas visible | CA-03 |
| T-25 | Llega una versión 1 nunca aplicada después de la 2 | 409 `VERSION_OBSOLETA`, totales intactos, fila `DESCARTADO` | CA-10 |
| T-26 | identity cae entre el commit de ballot y el suyo | Repetir: 200 en ballot y mesa `SUFRAGIO_CERRADO`; ningún voto nuevo | CA-05 |
| T-27 | ballot caído al cerrar | 503; mesa `ABIERTA` sin habilitaciones ni primeras firmas; reintento con la misma clave ejecuta | RNF-08 |
| T-28 | Habilitación o firma a la vez que el cierre | Entra antes o 409 | CA-05 |
| T-29 | Aplicadas 1 y 2, se reenvía la 1 idéntica (POST y `GET /eventos`) | 200 duplicado, totales de la 2 | CA-10 |
| T-30 | Dos firmas simultáneas de una habilitación, mismo y distinto mensaje | Una sola emisión; misma firma o 409 | CA-02 |
| T-31 | Reintento N8 con cierre en curso y tras `SUFRAGIO_CERRADO` | 200 misma firma; después 409 | CA-05 |
| T-32 | Códigos: colisión entre mesas, regeneración y límite de intentos | Código único; el anterior no sirve; 429 con `Retry-After` | CA-02 |
| T-33 | Token de un rol con ámbito incompleto, sobrante o ajeno | 401 si no cumple el schema; 403 si es de otra mesa | CA-11 |
| T-34 | Código ingresado a los 179 s y a los 181 s; confirmar el voto 10 minutos después de ingresar | Entra; 404 y se pide otro código; 201 | CA-02 |
| T-35 | Encabezado de la cabina | Proceso, recinto, mesa y circunscripción salen de `/cabina/sesiones` | CA-04 |

Las pruebas de la urna contra PostgreSQL están en `tests/integration/test_urna_cierre_pg.py`; necesitan `URNA_TEST_DSN` (servidor desechable) y prueban el SQL, no el servicio.
