# Análisis de integración

**Estado:** `IN_REVIEW`

## Hallazgos al aplicar D1 a D9
| ID | Problema | Impacto | Solución | Estado |
|---|---|---|---|---|
| A1 | Falta una ruta para que la cabina conozca mesa y clave pública antes de cegar | Sin ella no se puede implementar el voto | N4 | Resuelto (aprobado) |
| A2 | `/jrv/...`, `/eventos` y `/procesos` existen en varios servicios | Un gateway único no puede enrutar | N1 | Resuelto (aprobado) |
| A3 | No hay schema de la respuesta de papeletas, que consumen cabina, urna, actas y resultados | Cada uno inventaría el suyo | N7 | Resuelto (aprobado) |
| A4 | D3: reescribir una tabla compartida por varias mesas puede perder votos concurrentes o admitir uno tras el cierre | Integridad | `LOCK TABLE` en cierre y en voto | Probado el cierre con inserciones simultáneas |
| A5 | D2: `DROP COLUMN` no borra físicamente la huella | Privacidad | La huella se anula durante la reescritura | Resuelto |
| A6 | D5: `acta_id` como ACT-001-PRES-V1 colisiona entre procesos | CA-01 usa 3 procesos | Identificadores opacos únicos globales | Resuelto |
| A7 | El snapshot no distingue papeletas válidas de marcas | Multiselección errónea | `validos` y `marcas_validas` | Resuelto |
| A8 | La canonicalización no ordena listas | Hashes distintos entre P3 y P6 | Ordenar `opciones` | Resuelto |
| A9 | Idempotencia en habilitaciones guardaría elector y hora | Privacidad | Excepción | Resuelto |
| A10 | `UNIQUE(proceso_id, elector_ref)` impide reemitir un código vencido | Elector sin poder votar | Regenerar en la misma fila si no se firmó | Resuelto |
| A11 | Cerrar la mesa con un elector en cabina rechaza su voto | Pérdida de voto | N6 | Resuelto (aprobado) |
| A12 | Los DER de v1.6 no tienen tablas de recintos, JRV, territorios, candidatos, opciones ni preguntas | P1 debe diseñarlas; `opcion_id` sale de ahí | Schemas en specs/contracts/ y ficha P1 | Pendiente P1: tablas |
| A13 | `jrv_estado` usaba solo `jrv_id` como clave | Colisión entre procesos | PK compuesta | Resuelto |
| A14 | Un campo nuevo en el evento o snapshot rompe schemas estrictos | Cambios coordinados | VERSIONING_POLICY | Resuelto |

## Preguntas abiertas
| ID | Pregunta | Mientras tanto | Deciden |
|---|---|---|---|
| Q3 | ¿Qué copia del acta se concilia? | T1; la pública se carga además para su descarga | P4, P6 |
| Q5 | Quién comprueba que todas las mesas estén cerradas antes de finalizar un proceso | El administrador; `electoral` no consulta a otros | P1, P6 |
| Q6 | Qué autoridad firma una resolución extraordinaria (RF-74) | **Decidida (N28):** campo `autoridad` de texto, ejecuta REVISOR | P6, P8 |

## Resueltas con el enunciado
Cierre definitivo (presidente lo solicita, revisor verifica), criterios CA (sección 15), descuadre de participación (abre un incidente y «cero incidencias abiertas» bloquea el cierre), acreditación y plantillas (rutas nuevas).

## Verificado
`tools/validar_contratos.py`: schemas, ejemplos, OpenAPI sin `TODO`, hash, totales y trazabilidad RF/RNF/CA. `src/backend/db/urna_cierre.sql` probado en PostgreSQL 16 con inserciones simultáneas.

## No verificado
No hay código de servicios; ninguna integración se ha ejecutado. La firma ciega se probó entre la librería de la cabina (en Node) y Python (`tools/firma_ciega`), no en un navegador real. No se ha medido el OCR.
