# Ficha Persona 4 — acta-service

**Responsable:** Persona 4 · **Estado:** `DRAFT`

## 1. Propósito y límites
Plantillas, PDF, layout, firmas documentales y archivos. No modifica votos.

## 2. Propietario de datos
Plantillas versionadas, actas (instalación y escrutinio), archivos, firmantes, folio; dataset de 50 actas. Ver `datos.md` en la carpeta del servicio.

## 3. Consumidores y proveedores
Consume I8, I9. Provee I10 (panel), I11, I13. Ver DEPENDENCY_MATRIX.md.

## 4. Endpoints
Contrato: `specs/servicios/acta-service/openapi.yaml`.

| Método | Ruta | Quién | Request | Response | Origen |
|---|---|---|---|---|---|
| POST | `/plantillas` | ADMIN_ELECTORAL | plantilla-alta | plantilla | **nueva** |
| GET | `/plantillas` | ADMIN_ELECTORAL, AUDITOR | — | plantillas-lista | **nueva** |
| PUT | `/plantillas/{id}` | ADMIN_ELECTORAL | plantilla-alta | plantilla | **nueva** |
| GET | `/plantillas/{id}/previsualizacion` | ADMIN_ELECTORAL, AUDITOR | — | archivo | **nueva** |
| POST | `/actas` | PRESIDENTE_JRV, SECRETARIO_JRV | acta-solicitud | acta | v1.6 |
| GET | `/actas` | PRESIDENTE_JRV, SECRETARIO_JRV, REVISOR, AUDITOR, svc:reconciliation-service | — | actas-lista | **nueva** |
| GET | `/actas/{id}` | PRESIDENTE_JRV, SECRETARIO_JRV, REVISOR, AUDITOR, DELEGADO, svc:reconciliation-service, svc:ocr-service | — | acta | v1.6 |
| GET | `/actas/{id}/pdf` | PRESIDENTE_JRV, SECRETARIO_JRV, DELEGADO, REVISOR, AUDITOR | — | archivo | **nueva** |
| GET | `/actas/{id}/layout` | REVISOR, AUDITOR, svc:ocr-service | — | layout | **nueva** |
| POST | `/actas/{id}/archivos` | PRESIDENTE_JRV, SECRETARIO_JRV | multipart | acta-archivo | v1.6 |
| GET | `/actas/{id}/archivos` | PRESIDENTE_JRV, SECRETARIO_JRV, REVISOR, AUDITOR, svc:ocr-service, svc:reconciliation-service | — | actas-archivos | v1.6 |
| GET | `/actas/{id}/archivos/{archivo_id}` | REVISOR, AUDITOR, svc:ocr-service, svc:results-service | — | archivo | **nueva** |
| POST | `/actas/{id}/firmas` | PRESIDENTE_JRV, SECRETARIO_JRV | firmas-solicitud | acta | v1.6 |

## 5. Requests y responses
Ejemplos en `examples/` de esta carpeta (los comunes, en `specs/contracts/examples/`): `acta-jrv001.json`, `acta-archivo.json`, `layout.json`. Los schemas son propuesta: ajústalos por PR.

## 6. Schemas
`acta`, `acta-archivo`, `acta-solicitud`, `actas-archivos`, `actas-lista`, `firmas-solicitud`, `layout`, `plantilla`, `plantilla-alta`, `plantillas-lista`

## 7. Estados y transiciones
ESTADOS.md sección 6.

## 8. Reglas de negocio
RF-25, 43 a 49: cifras en números y letras, tres ejemplares, firman presidente, secretario y todos los vocales actuantes; delegados voluntarios; plantillas congeladas al publicar; marca académica; nunca sobrescribir.

## 9. Roles y permisos
Columna «Quién» de la tabla y `x-roles` / `x-servicios` en OpenAPI. Ámbito según AUTH_CONTRACT.

## 10. Idempotencia
General; cargas deduplicadas por hash.

## 11. Eventos
Ninguno.

## 12. Errores
404, 409, 413, 415, 422, 503. Formato de ERROR_CONTRACT.

## 13. Seguridad y privacidad
Verificar MIME real y tamaño; nombres de archivo generados por el servidor; sin firmas reales.

## 14. Persistencia
Base propia en PostgreSQL; sin FKs externas.

## 15. Fallos y resiliencia
Sin snapshot no hay acta.

## 16. Pruebas de contrato y de aceptación
CA-06, CA-08.

## 17. Trazabilidad RF/RNF/CA
RF-25, 43..49.

## 18. Preguntas pendientes
- [ ] Copia a conciliar (Q3).
- [ ] Casillas según el instructivo CNE 2025, p. 11.
- [ ] Coordenadas reales del layout.

## 19. Aprobación de consumidores
| Revisor | Fecha | Resultado |
|---|---|---|
| P5 |  |  |
| P6 |  |  |
| P7 |  |  |
| P8 |  |  |

## Tu entrega
- **Lee:** README, ANALISIS_INTEGRACION, specs/contracts/*.md, ESTADOS, DEPENDENCY_MATRIX y los YAML de quienes consumes.
- **Entrega:** un PR con tu OpenAPI revisado, schemas, ejemplos y esta ficha actualizada.
- **Criterio de aceptación:** el validador pasa, tus consumidores firman y no rompes el checklist.
- **Cambios a la base:** según CONTRACT_REVIEW_WORKFLOW.md; no edites contratos ajenos sin su dueño.
