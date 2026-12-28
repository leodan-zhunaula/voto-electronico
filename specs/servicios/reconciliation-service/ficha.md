# Ficha Persona 6 — reconciliation-service

**Responsable:** Persona 6 · **Estado:** `DRAFT`

## 1. Propósito y límites
Cotejo, revisión humana y cierre definitivo. No modifica urna ni snapshot.

## 2. Propietario de datos
Conciliaciones, correcciones, verificaciones de firmas, revisiones, cierres y outbox. Ver `datos.md` en la carpeta del servicio.

## 3. Consumidores y proveedores
Consume I12–I15, I21. Provee I16, I18. Ver DEPENDENCY_MATRIX.md.

## 4. Endpoints
Contrato: `specs/servicios/reconciliation-service/openapi.yaml`.

| Método | Ruta | Quién | Request | Response | Origen |
|---|---|---|---|---|---|
| POST | `/conciliaciones` | PRESIDENTE_JRV, SECRETARIO_JRV | conciliacion-solicitud | conciliacion | v1.6 |
| GET | `/conciliaciones/{id}` | PRESIDENTE_JRV, SECRETARIO_JRV, REVISOR, AUDITOR | — | conciliacion | **nueva** |
| POST | `/conciliaciones/{id}/correcciones` | PRESIDENTE_JRV, SECRETARIO_JRV | correccion-solicitud | conciliacion | **nueva** |
| POST | `/conciliaciones/{id}/verificacion-firmas` | REVISOR | verificacion-firmas-solicitud | conciliacion | **nueva** |
| GET | `/revisiones` | REVISOR, AUDITOR, svc:results-service | — | revisiones-lista | v1.6 |
| POST | `/revisiones/{id}/resoluciones` | REVISOR | resolucion-solicitud | conciliacion | v1.6 |
| GET | `/jrv/{jrv_id}/estado-conciliacion` | PRESIDENTE_JRV, REVISOR, AUDITOR, ADMIN_ELECTORAL | — | estado-conciliacion | **nueva** |
| POST | `/jrv/{jrv_id}/cierre-definitivo` | PRESIDENTE_JRV | cierre-solicitud | evento-jrv-cerrada-definitiva | v1.6 |
| POST | `/jrv/{jrv_id}/resoluciones-extraordinarias` | REVISOR | resolucion-extraordinaria-solicitud | evento-jrv-cerrada-definitiva | **nueva** |
| GET | `/eventos` | AUDITOR, svc:results-service | — | eventos-lista | v1.6 |

## 5. Requests y responses
Ejemplos en `examples/` de esta carpeta (los comunes, en `specs/contracts/examples/`): `conciliacion-jrv002-observada.json`, `evento-jrv001.json`, `error-cierre-bloqueado.json`. Los schemas son propuesta: ajústalos por PR.

## 6. Schemas
`cierre-solicitud`, `conciliacion`, `conciliacion-solicitud`, `correccion-solicitud`, `estado-conciliacion`, `evento-jrv-cerrada-definitiva`, `eventos-lista`, `resolucion-extraordinaria-solicitud`, `resolucion-solicitud`, `revisiones-lista`, `verificacion-firmas-solicitud`

## 7. Estados y transiciones
ESTADOS.md secciones 8 y 9.

## 8. Reglas de negocio
Campo a campo y número/letras (RF-54, 58); revisor distinto del operador (quien cargó, concilió o corrigió recibe `403`); verificación humana de firmas; el presidente solicita el cierre; nunca editar votos.

## 9. Roles y permisos
Columna «Quién» de la tabla y `x-roles` / `x-servicios` en OpenAPI. Ámbito según AUTH_CONTRACT.

## 10. Idempotencia
General; `UNIQUE(proceso_id, jrv_id)` en cierres.

## 11. Eventos
Produce JRV_CERRADA_DEFINITIVA.

## 12. Errores
409 CIERRE_BLOQUEADO; 503. Formato de ERROR_CONTRACT.

## 13. Seguridad y privacidad
Solo totales.

## 14. Persistencia
Base propia en PostgreSQL; sin FKs externas.

## 15. Fallos y resiliencia
Ante 503 queda pendiente; outbox con backoff. Un `409` o `422` de `results` deja el evento `BLOQUEADO` con alerta, sin reintentos (ADR-007). `409 VERSION_OBSOLETA` lo deja `DESCARTADO`.

## 16. Pruebas de contrato y de aceptación
CA-06, CA-07, CA-08, CA-09; 409 con cualquier condición pendiente.

## 17. Trazabilidad RF/RNF/CA
RF-58..65.

## 18. Preguntas pendientes
- [ ] Q3.
- [x] Q6: el REVISOR ejecuta y registra la autoridad como texto (N28).
- [ ] Clasificación de causas de revisión.

## 19. Aprobación de consumidores
| Revisor | Fecha | Resultado |
|---|---|---|
| P7 |  |  |
| P2 |  |  |
| P8 |  |  |

## Tu entrega
- **Lee:** README, ANALISIS_INTEGRACION, specs/contracts/*.md, ESTADOS, DEPENDENCY_MATRIX y los YAML de quienes consumes.
- **Entrega:** un PR con tu OpenAPI revisado, schemas, ejemplos y esta ficha actualizada.
- **Criterio de aceptación:** el validador pasa, tus consumidores firman y no rompes el checklist.
- **Cambios a la base:** según CONTRACT_REVIEW_WORKFLOW.md; no edites contratos ajenos sin su dueño.
