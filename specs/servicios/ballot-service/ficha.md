# Ficha Persona 3 — ballot-service

**Responsable:** Persona 3 · **Estado:** `DRAFT`

## 1. Propósito y límites
Canje único, urna, escrutinio y snapshot. No conoce electores.

## 2. Propietario de datos
db-urna: credenciales canjeadas, papeletas, votos, mesas cerradas, configuración de mesa, snapshots. La urna vacía exige cero filas en las tres primeras. Ver `datos.md` en la carpeta del servicio.

## 3. Consumidores y proveedores
Consume I3, I4. Provee I6, I7, I9, I12, I19. Ver DEPENDENCY_MATRIX.md.

## 4. Endpoints
Contrato: `specs/servicios/ballot-service/openapi.yaml`.

| Método | Ruta | Quién | Request | Response | Origen |
|---|---|---|---|---|---|
| POST | `/urna/sufragios` | pública | sufragio-request | sufragio-response | v1.6 |
| GET | `/jrv/{jrv_id}/urna-vacia` | svc:identity-jrv-service | — | urna-vacia | **nueva** |
| POST | `/jrv/{jrv_id}/snapshots` | svc:identity-jrv-service | snapshot-solicitud | snapshots-response | v1.6 |
| GET | `/jrv/{jrv_id}/escrutinio/{papeleta_id}` | PRESIDENTE_JRV, SECRETARIO_JRV, AUDITOR, svc:acta-service, svc:reconciliation-service | — | snapshot | v1.6 |
| GET | `/jrv/{jrv_id}/conteo-control` | svc:identity-jrv-service | — | conteo-control | v1.6 |

## 5. Requests y responses
Ejemplos en `examples/` de esta carpeta (los comunes, en `specs/contracts/examples/`): `sufragio-request.json`, `snapshot-jrv001-pres.json`, `conteo-control.json`, `error-urna-credencial-canjeada.json`. Los schemas son propuesta: ajústalos por PR.

## 6. Schemas
`conteo-control`, `snapshot`, `snapshot-solicitud`, `snapshots-response`, `sufragio-request`, `sufragio-response`, `urna-vacia`

## 7. Estados y transiciones
ESTADOS.md sección 5.

## 8. Reglas de negocio
IDEMPOTENCY_CONTRACT (pasos 1–5); una entrada por papeleta aplicable (repetidas, faltantes, ajenas o fuera de `min`/`max`: 422, ADR-010 §8); opción B (`papeletas` y `votos` sin relación); ceros incluidos; cierre con `src/backend/db/urna_cierre.sql`.

## 9. Roles y permisos
Columna «Quién» de la tabla y `x-roles` / `x-servicios` en OpenAPI. Ámbito según AUTH_CONTRACT.

## 10. Idempotencia
Sin header; `hash_token` + huella.

## 11. Eventos
Ninguno.

## 12. Errores
403 FIRMA_INVALIDA; 409 CREDENCIAL_CANJEADA o SUFRAGIO_CERRADO; 422; 503. `request_id` null. Formato de ERROR_CONTRACT.

## 13. Seguridad y privacidad
Sin sub, IP, X-Request-Id, horas, autoincrementos ni logs por sufragio; `track_commit_timestamp=off`; red interna para db-urna.

## 14. Persistencia
Base propia en PostgreSQL; sin FKs externas.

## 15. Fallos y resiliencia
Transacción atómica; reintento seguro.

## 16. Pruebas de contrato y de aceptación
CA-03, CA-04, CA-05; doble canje concurrente; voto durante el cierre; snapshot recalculado idéntico; multiselección.

## 17. Trazabilidad RF/RNF/CA
RF-31, 33..35, 40..42; RNF-02, 03.

## 18. Preguntas pendientes
- [ ] Validar D2, D3 y D4 y la librería de firma ciega.
- [ ] Publicar vectores de prueba navegador ↔ Python (hay prototipo de P8 en `tools/firma_ciega`; falta navegador real).
- [ ] Tamaño mínimo de mesa y unanimidad como límite de anonimato.

## 19. Aprobación de consumidores
| Revisor | Fecha | Resultado |
|---|---|---|
| P2 |  |  |
| P4 |  |  |
| P6 |  |  |
| P8 |  |  |

## Tu entrega
- **Lee:** README, ANALISIS_INTEGRACION, specs/contracts/*.md, ESTADOS, DEPENDENCY_MATRIX y los YAML de quienes consumes.
- **Entrega:** un PR con tu OpenAPI revisado, schemas, ejemplos y esta ficha actualizada.
- **Criterio de aceptación:** el validador pasa, tus consumidores firman y no rompes el checklist.
- **Cambios a la base:** según CONTRACT_REVIEW_WORKFLOW.md; no edites contratos ajenos sin su dueño.
