# Ficha Persona 7 — results-service

**Responsable:** Persona 7 · **Estado:** `DRAFT`

## 1. Propósito y límites
Proyección pública de cierres definitivos. No altera votos ni cierra mesas.

## 2. Propietario de datos
Eventos procesados, agregados y estado de sincronización. Ver `datos.md` en la carpeta del servicio.

## 3. Consumidores y proveedores
Consume I16, I17, I18. Ver DEPENDENCY_MATRIX.md.

## 4. Endpoints
Contrato: `specs/servicios/results-service/openapi.yaml`.

| Método | Ruta | Quién | Request | Response | Origen |
|---|---|---|---|---|---|
| POST | `/eventos` | svc:reconciliation-service | evento-jrv-cerrada-definitiva | evento-recibido | v1.6 |
| GET | `/publico/procesos` | pública | — | publico-procesos | v1.6 |
| GET | `/publico/resultados` | pública | — | resultados-publicos | v1.6 |
| GET | `/publico/jrv/{jrv_id}` | pública | — | publico-jrv | v1.6 |
| GET | `/publico/jrv/{jrv_id}/actas/{acta_id}` | pública | — | archivo | **nueva** |

## 5. Requests y responses
Ejemplos en `examples/` de esta carpeta (los comunes, en `specs/contracts/examples/`): `resultados-parciales.json`, `resultados-consolidados.json`, `evento-recibido.json`. Los schemas son propuesta: ajústalos por PR.

## 6. Schemas
`evento-jrv-cerrada-definitiva`, `evento-recibido`, `publico-jrv`, `publico-procesos`, `resultados-publicos`

## 7. Estados y transiciones
ESTADOS.md sección 10.

## 8. Reglas de negocio
RF-66 a 74: solo mesas CERRADA_DEFINITIVA; filtros por dignidad y territorio; denominador explícito; multiselección por marcas; actualización sin recargar; sin ganadores; version n+1 reemplaza.

## 9. Roles y permisos
Columna «Quién» de la tabla y `x-roles` / `x-servicios` en OpenAPI. Ámbito según AUTH_CONTRACT.

## 10. Idempotencia
(proceso_id, jrv_id, version) + payload_hash.

## 11. Eventos
Consume JRV_CERRADA_DEFINITIVA.

## 12. Errores
409, 422, 503. Formato de ERROR_CONTRACT.

Precedencia (EVENT_CONTRACT): duplicado idéntico `200`, aunque esté reemplazado; `409 VERSION_OBSOLETA` solo para una versión menor nunca aplicada; no cambia totales.

## 13. Seguridad y privacidad
API pública sin datos personales.

## 14. Persistencia
Base propia en PostgreSQL; sin FKs externas.

## 15. Fallos y resiliencia
Replay con GET /eventos; `retraso: true` si > 2 min.

## 16. Pruebas de contrato y de aceptación
CA-10, CA-12: parcial 45/70 = 64,29 %; final 75/120 = 62,50 %; total 140.

## 17. Trazabilidad RF/RNF/CA
RF-66..74; RNF-09.

## 18. Preguntas pendientes
- [ ] Intervalo de actualización y umbral de atraso.

## 19. Aprobación de consumidores
| Revisor | Fecha | Resultado |
|---|---|---|
| P6 |  |  |
| P8 |  |  |

## Tu entrega
- **Lee:** README, ANALISIS_INTEGRACION, specs/contracts/*.md, ESTADOS, DEPENDENCY_MATRIX y los YAML de quienes consumes.
- **Entrega:** un PR con tu OpenAPI revisado, schemas, ejemplos y esta ficha actualizada.
- **Criterio de aceptación:** el validador pasa, tus consumidores firman y no rompes el checklist.
- **Cambios a la base:** según CONTRACT_REVIEW_WORKFLOW.md; no edites contratos ajenos sin su dueño.
