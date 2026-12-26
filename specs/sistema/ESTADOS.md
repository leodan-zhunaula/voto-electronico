# Máquinas de estados

**Estado:** `DRAFT`. Los estados de mesa son los de la sección 11 del enunciado. Sesiones pendientes al cerrar (RF-39): los códigos sin firma vencen; el presidente confirma las cabinas vacías; una credencial firmada y no canjeada queda como descuadre registrado en un incidente. El 401 y el 403 aplican a toda transición protegida.

## 1. Proceso electoral (P1)
BORRADOR → PREPARADO → HABILITADO → CERRADO → CONCILIACION → FINALIZADO

| Entidad / origen | Acción | Actor | Precondiciones | Destino | Efectos / evento | Errores | Repetición |
|---|---|---|---|---|---|---|---|
| — | crear o duplicar | ADMIN | datos válidos | BORRADOR | nueva versión | 409, 422 | misma clave |
| BORRADOR | completar | ADMIN | dignidades y candidaturas válidas | PREPARADO | — | 422 | misma clave |
| PREPARADO | publicar | ADMIN | papeletas generables | HABILITADO | congela configuración (N2) | 409 | devuelve igual |
| HABILITADO | POST /procesos/{id}/estado | ADMIN | todas las mesas cerradas (Q5) | CERRADO | — | 409 | misma clave |
| CERRADO | POST /procesos/{id}/estado | ADMIN | — | CONCILIACION | — | 409 | misma clave |
| CONCILIACION | POST /procesos/{id}/estado | ADMIN | todas las mesas con cierre definitivo (Q5) | FINALIZADO | — | 409 | misma clave |

## 2. Papeleta / configuración (P1)
EDITABLE → CONGELADA

| Entidad / origen | Acción | Actor | Precondiciones | Destino | Efectos / evento | Errores | Repetición |
|---|---|---|---|---|---|---|---|
| EDITABLE | publicar proceso | ADMIN | reglas completas | CONGELADA | fija config_version | 422 | sin efecto |
| CONGELADA | editar | cualquiera | — | CONGELADA | rechazada | 409 | — |

## 3. JRV (sección 11 del enunciado; cada servicio escribe solo su fase)
CONFIGURADA → INSTALADA → ABIERTA → SUFRAGIO_CERRADO (identity) → ESCRUTADA (ballot) → CONCILIACION ↔ EN_REVISION → CERRADA_DEFINITIVA (reconciliation) → PUBLICADA (results)

| Entidad / origen | Acción | Actor | Precondiciones | Destino | Efectos / evento | Errores | Repetición |
|---|---|---|---|---|---|---|---|
| CONFIGURADA | instalacion | PRESIDENTE_JRV | miembros presentes, urna vacía, `mesas_config` cargada en ballot | INSTALADA | acta de instalación en acta-service | 409, 503 | misma clave |
| INSTALADA | apertura | PRESIDENTE_JRV | proceso HABILITADO, calendario, urna vacía | ABIERTA | evidencia de apertura | 409, 503 | misma clave |
| ABIERTA | cierre-sufragio | PRESIDENTE_JRV | sin códigos vigentes; cabinas vacías | SUFRAGIO_CERRADO, solo cuando ballot confirma (ADR-011, N15) | cierre en curso, snapshots, reescribe habilitaciones; incidente si hay descuadre | 409, 503 | repite hasta que ballot confirme |
| SUFRAGIO_CERRADO | snapshots | identity (servicio) | urna cerrada | ESCRUTADA | GET escrutinio disponible | 409, 503 | mismos snapshots |
| ESCRUTADA | actas, firmas, carga y lectura | miembros JRV | — | CONCILIACION | POST /conciliaciones | — | — |
| CONCILIACION | diferencia o falta de evidencia | reconciliation | — | EN_REVISION | abre revisión | — | — |
| EN_REVISION | evidencia admitida | REVISOR | distinto del operador | CONCILIACION | — | 403, 409 | — |
| CONCILIACION | cierre-definitivo | PRESIDENTE_JRV | condiciones de la sección 9 | CERRADA_DEFINITIVA | outbox | 409 CIERRE_BLOQUEADO | un solo evento |
| CERRADA_DEFINITIVA | POST /eventos | reconciliation (servicio) | schema válido | PUBLICADA | suma una vez | 409, 422 | 200 si idéntico, aunque ya esté reemplazado |

## 4. Habilitación / credencial (P2)
EMITIDA → FIRMADA, o EMITIDA → VENCIDA → EMITIDA

| Entidad / origen | Acción | Actor | Precondiciones | Destino | Efectos / evento | Errores | Repetición |
|---|---|---|---|---|---|---|---|
| — | habilitaciones | miembro JRV | mesa ABIERTA sin cierre en curso, elector elegible | EMITIDA | código de 180 s para ingresar en la cabina | 409 | UNIQUE |
| EMITIDA | cabina/firmas, al ingresar el código (N19) | cabina | código vigente, mesa ABIERTA sin cierre en curso; bloquea la habilitación | FIRMADA | expira_en = NULL: votar no tiene límite de tiempo; hash del mensaje hasta el cierre | 409, 422, 429 | mismo mensaje: misma firma (N8) |
| FIRMADA | cabina/firmas (mismo mensaje) | cabina | mesa sin SUFRAGIO_CERRADO, también con cierre en curso (ADR-011, N15) | FIRMADA | no emite otra credencial | 409, 429 | misma firma |
| EMITIDA | expira | tiempo | sin firma | VENCIDA | — | — | — |
| VENCIDA | habilitaciones | miembro JRV | sin firma | EMITIDA | nuevo código, misma fila | 409 | — |

## 5. Sufragio (P3)
(sin registro) → ACEPTADO

| Entidad / origen | Acción | Actor | Precondiciones | Destino | Efectos / evento | Errores | Repetición |
|---|---|---|---|---|---|---|---|
| — | urna/sufragios | cabina | firma válida, sin `jrv_cerradas`, reglas | ACEPTADO | credencial y votos; sin evento | 403, 409, 422 | 200 si idéntico |

## 6. Acta (P4)
GENERADA → CARGADA; cualquiera → ANULADA

| Entidad / origen | Acción | Actor | Precondiciones | Destino | Efectos / evento | Errores | Repetición |
|---|---|---|---|---|---|---|---|
| — | POST /actas | PRESIDENTE o SECRETARIO | snapshot disponible | GENERADA | PDF y layout | 404, 409, 503 | misma clave |
| GENERADA | cargar archivo | miembro JRV | MIME y ≤ 15 MB | CARGADA | nueva versión de archivo | 413, 415 | hash |
| CARGADA | recaptura | miembro JRV | solicitada en revisión | CARGADA | versión nueva, no borra | 409 | — |
| GENERADA, CARGADA | POST /actas (regenerar) | miembro JRV | justificación | ANULADA | crea la versión n+1 | 409 | misma clave |

## 7. OCR (P5)
EN_COLA → PROCESANDO → COMPLETADA o FALLIDA

| Entidad / origen | Acción | Actor | Precondiciones | Destino | Efectos / evento | Errores | Repetición |
|---|---|---|---|---|---|---|---|
| — | POST /lecturas | panel de actas | archivo existe | EN_COLA | — | 404, 503 | devuelve la existente; forzar_relectura crea otra |
| EN_COLA | procesar | ocr | — | PROCESANDO | — | — | — |
| PROCESANDO | terminar | ocr | — | COMPLETADA | salida inmutable | — | — |
| PROCESANDO | fallar | ocr | — | FALLIDA | nunca aprueba | — | relectura |

## 8. Conciliación y revisión (P6)
OBSERVADA → PENDIENTE_VERIFICACION → CONCILIADA; revisión PENDIENTE → RESUELTA, RECAPTURA_SOLICITADA o ESCALADA

| Entidad / origen | Acción | Actor | Precondiciones | Destino | Efectos / evento | Errores | Repetición |
|---|---|---|---|---|---|---|---|
| — | POST /conciliaciones | operador (miembro JRV) | snapshot, acta, lectura COMPLETADA | PENDIENTE_VERIFICACION | cifras iguales | 404, 503 | misma clave |
| — | POST /conciliaciones | operador | diferencia, baja confianza, falta página o firma | OBSERVADA | revisión PENDIENTE | — | misma clave |
| OBSERVADA | correcciones | operador | prueba visual | OBSERVADA | conserva el OCR original | 409, 422 | misma clave |
| OBSERVADA | resolver: aprueba corrección | REVISOR ≠ operador | cifras iguales al snapshot | PENDIENTE_VERIFICACION | revisión RESUELTA | 403, 409 | 409 |
| OBSERVADA | resolver: recaptura | REVISOR ≠ operador | — | OBSERVADA | RECAPTURA_SOLICITADA; nueva lectura y conciliación | 403, 409 | 409 |
| OBSERVADA | resolver: escala | REVISOR ≠ operador | el documento difiere del conteo | OBSERVADA | ESCALADA; mesa bloqueada; nunca se editan votos | 403, 409 | 409 |
| PENDIENTE_VERIFICACION | verificacion-firmas | REVISOR ≠ operador | todos los requeridos verificados y páginas completas | CONCILIADA | delegado sin firma no bloquea | 403, 409, 422 | misma clave |

Quien cargó el acta, creó la conciliación o la corrigió no puede revisarla ni aprobarla: `403 AMBITO_NO_AUTORIZADO`, aunque tenga el rol REVISOR. `409` queda para conflictos de estado.

## 9. Cierre definitivo (P6)
ABIERTO → DEFINITIVO

| Entidad / origen | Acción | Actor | Precondiciones | Destino | Efectos / evento | Errores | Repetición |
|---|---|---|---|---|---|---|---|
| ABIERTO | cierre-definitivo | PRESIDENTE_JRV | sufragio cerrado; snapshot válido; documentos presentes (instalación y escrutinio); firmas verificadas; todo CONCILIADA; cero incidencias y revisiones abiertas | DEFINITIVO | outbox JRV_CERRADA_DEFINITIVA | 409 CIERRE_BLOQUEADO, 503 | 409, un solo evento |
| DEFINITIVO | resolucion-extraordinaria | REVISOR | evidencia y autoridad | DEFINITIVO | evento version n+1 que reemplaza | 403, 409 | misma clave |

## 10. Publicación (P7)
PENDIENTE o EN_REVISION → PUBLICADA

| Entidad / origen | Acción | Actor | Precondiciones | Destino | Efectos / evento | Errores | Repetición |
|---|---|---|---|---|---|---|---|
| PENDIENTE | hay revisión abierta | consulta a P6 | — | EN_REVISION | solo para el avance | 503: marca retraso | — |
| PENDIENTE, EN_REVISION | POST /eventos | reconciliation | schema válido, versión mayor que la aplicada | PUBLICADA | suma una vez o reemplaza | 409, 422 | 200 si idéntico |
