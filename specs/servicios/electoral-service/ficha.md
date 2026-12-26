# Ficha Persona 1 — electoral-service

**Responsable:** Persona 1 · **Estado:** `DRAFT`

## 1. Propósito y límites
Catálogos, procesos, candidaturas, reglas, dignidades, papeletas y congelamiento. No tiene padrón ni resultados.

## 2. Propietario de datos
Catálogos (14), procesos, dignidades por proceso, participaciones, inscripciones, preguntas, reglas, papeletas, JRV y recintos. Ver `datos.md` en la carpeta del servicio.

## 3. Consumidores y proveedores
I1, I2, I3, I8, I15, I17, I24 (proveedor en todas). Ver DEPENDENCY_MATRIX.md.

## 4. Endpoints
Contrato: `specs/servicios/electoral-service/openapi.yaml`.

| Método | Ruta | Quién | Request | Response | Origen |
|---|---|---|---|---|---|
| GET/POST/PUT/PATCH | 14 catálogos: tipos-organizacion … jrv | ADMIN_ELECTORAL (AUDITOR lee) | {catálogo}-alta | {catálogo}-item | v1.6 y nuevas |
| POST | `/organizaciones/{id}/logotipo` | ADMIN_ELECTORAL | multipart | organizaciones-item | **nueva** |
| POST | `/candidatos/{id}/fotografia` | ADMIN_ELECTORAL | multipart | candidatos-item | **nueva** |
| POST | `/procesos` | ADMIN_ELECTORAL | proceso-alta | proceso | v1.6 |
| GET | `/procesos` | ADMIN_ELECTORAL, AUDITOR, svc:results-service | — | procesos-lista | **nueva** |
| GET | `/archivos/{archivo_id}` | pública, solo lectura | — | imagen (PNG, JPEG, WebP) | **nueva** |
| GET | `/procesos/{id}` | ADMIN_ELECTORAL, AUDITOR, svc:identity-jrv-service, svc:results-service, svc:acta-service | — | proceso | **nueva** |
| PUT | `/procesos/{id}` | ADMIN_ELECTORAL | proceso-alta | proceso | **nueva** |
| POST | `/procesos/{id}/duplicar` | ADMIN_ELECTORAL | proceso-alta | proceso | **nueva** |
| POST | `/procesos/{id}/estado` | ADMIN_ELECTORAL | proceso-estado-solicitud | proceso | **nueva** |
| PUT | `/procesos/{id}/dignidades` | ADMIN_ELECTORAL | proceso-dignidades | proceso-dignidades | **nueva** |
| PUT | `/procesos/{id}/participaciones` | ADMIN_ELECTORAL | proceso-participaciones | proceso-participaciones | **nueva** |
| POST | `/procesos/{id}/inscripciones` | ADMIN_ELECTORAL | inscripcion-alta | inscripcion | v1.6 |
| GET | `/procesos/{id}/inscripciones` | ADMIN_ELECTORAL, AUDITOR | — | inscripciones-lista | **nueva** |
| PATCH | `/procesos/{id}/inscripciones/{inscripcion_id}` | ADMIN_ELECTORAL | inscripcion-estado-solicitud | inscripcion | **nueva** |
| POST | `/procesos/{id}/preguntas` | ADMIN_ELECTORAL | pregunta-alta | pregunta | **nueva** |
| GET | `/procesos/{id}/preguntas` | ADMIN_ELECTORAL, AUDITOR | — | preguntas-lista | **nueva** |
| PUT | `/procesos/{id}/preguntas/{pregunta_id}` | ADMIN_ELECTORAL | pregunta-alta | pregunta | **nueva** |
| GET | `/procesos/{id}/previsualizacion` | ADMIN_ELECTORAL, AUDITOR | — | previsualizacion | **nueva** |
| POST | `/procesos/{id}/publicar` | ADMIN_ELECTORAL | mesa-accion-solicitud | proceso | v1.6 |
| GET | `/procesos/{id}/papeletas` | ADMIN_ELECTORAL, AUDITOR, PRESIDENTE_JRV, SECRETARIO_JRV, svc:identity-jrv-service, svc:ballot-service, svc:acta-service, svc:reconciliation-service | — | papeletas-jrv | v1.6 |
| GET | `/procesos/{id}/jrv` | ADMIN_ELECTORAL, svc:identity-jrv-service, svc:reconciliation-service, svc:results-service | — | jrv-aplicables | **nueva** |

## 5. Requests y responses
Ejemplos en `examples/` de esta carpeta (los comunes, en `specs/contracts/examples/`): `papeletas-jrv001.json`, `jrv-aplicables.json`. Los schemas son propuesta: ajústalos por PR.

## 6. Schemas
`alianzas-alta`, `alianzas-item`, `alianzas-lista`, `ambitos-alta`, `ambitos-item`, `ambitos-lista`, `candidatos-alta`, `candidatos-item`, `candidatos-lista`, `circunscripciones-alta`, `circunscripciones-item`, `circunscripciones-lista`, `dignidades-alta`, `dignidades-item`, `dignidades-lista`, `estado-cambio`, `inscripcion`, `inscripcion-alta`, `inscripcion-estado-solicitud`, `inscripciones-lista`, `jrv-alta`, `jrv-aplicables`, `jrv-item`, `jrv-lista`, `mesa-accion-solicitud`, `modalidades-alta`, `modalidades-item`, `modalidades-lista`, `organizaciones-alta`, `organizaciones-item`, `organizaciones-lista`, `papeletas-jrv`, `pregunta`, `pregunta-alta`, `preguntas-lista`, `previsualizacion`, `proceso`, `proceso-alta`, `proceso-dignidades`, `proceso-estado-solicitud`, `proceso-participaciones`, `procesos-lista`, `recintos-alta`, `recintos-item`, `recintos-lista`, `reglas-alta`, `reglas-item`, `reglas-lista`, `territorios-alta`, `territorios-item`, `territorios-lista`, `tipos-dignidad-alta`, `tipos-dignidad-item`, `tipos-dignidad-lista`, `tipos-organizacion-alta`, `tipos-organizacion-item`, `tipos-organizacion-lista`, `tipos-proceso-alta`, `tipos-proceso-item`, `tipos-proceso-lista`

## 7. Estados y transiciones
ESTADOS.md secciones 1 y 2.

## 8. Reglas de negocio
RF-01 a 22 y 26-27: unicidad, inactivación lógica, solo inscripciones HABILITADA pasan a papeleta, preguntas sin organización obligatoria, papeletas por territorio de la mesa, 409 a todo cambio tras publicar. `papeletas-jrv` entrega los textos de la cabina (`presentacion`, `circunscripcion_nombre`) y las papeletas en el orden en que se muestran (N20).

## 9. Roles y permisos
Columna «Quién» de la tabla y `x-roles` / `x-servicios` en OpenAPI. Ámbito según AUTH_CONTRACT.

## 10. Idempotencia
General en POST. `publicar` repetido no cambia nada.

## 11. Eventos
Ninguno en v1.

## 12. Errores
404, 409 (duplicado o congelado), 422 (regla). Formato de ERROR_CONTRACT.

## 13. Seguridad y privacidad
Sin datos personales del padrón ni resultados.

## 14. Persistencia
Base propia en PostgreSQL; sin FKs externas.

## 15. Fallos y resiliencia
Si cae: no se abren mesas; ballot y results usan su copia.

## 16. Pruebas de contrato y de aceptación
CA-01, CA-13, CA-14, CA-15, CA-16.

## 17. Trazabilidad RF/RNF/CA
RF-01..22, 26, 27; CA-01, CA-13..16.

## 18. Preguntas pendientes
- [ ] Diseñar las tablas que faltan (A12) a partir de los schemas.
- [ ] Reglas de compatibilidad de alianzas y elegibilidad.
- [ ] P1: revisar los campos de presentación de `papeletas-jrv` (N20).
- [ ] Segunda vuelta: candidaturas habilitadas por convocatoria.

## 19. Aprobación de consumidores
| Revisor | Fecha | Resultado |
|---|---|---|
| P2 |  |  |
| P3 |  |  |
| P4 |  |  |
| P6 |  |  |
| P7 |  |  |
| P8 |  |  |

## Tu entrega
- **Lee:** README, ANALISIS_INTEGRACION, specs/contracts/*.md, ESTADOS, DEPENDENCY_MATRIX y los YAML de quienes consumes.
- **Entrega:** un PR con tu OpenAPI revisado, schemas, ejemplos y esta ficha actualizada.
- **Criterio de aceptación:** el validador pasa, tus consumidores firman y no rompes el checklist.
- **Cambios a la base:** según CONTRACT_REVIEW_WORKFLOW.md; no edites contratos ajenos sin su dueño.
