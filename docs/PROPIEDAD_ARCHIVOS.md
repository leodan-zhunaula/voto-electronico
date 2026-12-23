# Quién es dueño de cada archivo

Cambia solo lo tuyo. Si un schema aparece usado por otro servicio, ese dueño revisa el PR.

## OpenAPI, fichas y modelos
| Servicio | Dueño | Archivos |
|---|---|---|
| electoral-service | P1 | `specs/contracts/openapi/electoral-service.yaml`, `specs/servicios/electoral-service.md`, `src/backend/services/electoral-service/` |
| identity-jrv-service | P2 | `specs/contracts/openapi/identity-jrv-service.yaml`, `specs/servicios/identity-jrv-service.md`, `src/backend/services/identity-jrv-service/` |
| ballot-service | P3 | `specs/contracts/openapi/ballot-service.yaml`, `specs/servicios/ballot-service.md`, `src/backend/services/ballot-service/` |
| acta-service | P4 | `specs/contracts/openapi/acta-service.yaml`, `specs/servicios/acta-service.md`, `src/backend/services/acta-service/` |
| ocr-service | P5 | `specs/contracts/openapi/ocr-service.yaml`, `specs/servicios/ocr-service.md`, `src/backend/services/ocr-service/` |
| reconciliation-service | P6 | `specs/contracts/openapi/reconciliation-service.yaml`, `specs/servicios/reconciliation-service.md`, `src/backend/services/reconciliation-service/` |
| results-service | P7 | `specs/contracts/openapi/results-service.yaml`, `specs/servicios/results-service.md`, `src/backend/services/results-service/` |
| assistant-service | P5 (opcional) | `specs/contracts/openapi/assistant-service.yaml`, `specs/servicios/assistant-service.md`, `src/backend/services/assistant-service/` |

## Schemas y ejemplos
| Schema (specs/contracts/schemas/) | Dueño | Lo usan | Ejemplos |
|---|---|---|---|
| `acta-archivo.schema.json` | P4 | acta | `acta-archivo.json` |
| `acta-solicitud.schema.json` | P4 | acta | `acta-solicitud.json` |
| `acta.schema.json` | P4 | acta | `acta-instalacion-jrv001.json`, `acta-jrv001.json` |
| `actas-archivos.schema.json` | P4 | acta | `actas-archivos.json` |
| `actas-lista.schema.json` | P4 | acta | `actas-lista.json` |
| `alianzas-alta.schema.json` | P1 | electoral | `alianzas-alta.json` |
| `alianzas-item.schema.json` | P1 | electoral | `alianzas-item.json` |
| `alianzas-lista.schema.json` | P1 | electoral | `alianzas-lista.json` |
| `ambitos-alta.schema.json` | P1 | electoral | `ambitos-alta.json` |
| `ambitos-item.schema.json` | P1 | electoral | `ambitos-item.json` |
| `ambitos-lista.schema.json` | P1 | electoral | `ambitos-lista.json` |
| `asistente-respuesta.schema.json` | P5 | assistant | `asistente-respuesta.json` |
| `asistente-solicitud.schema.json` | P5 | assistant | `asistente-solicitud.json` |
| `cabina-sesion-request.schema.json` | P2 | identity-jrv | `cabina-sesion-request.json` |
| `cabina-sesion-response.schema.json` | P2 | identity-jrv | `cabina-sesion-response.json` |
| `candidatos-alta.schema.json` | P1 | electoral | `candidatos-alta.json` |
| `candidatos-item.schema.json` | P1 | electoral | `candidatos-item.json` |
| `candidatos-lista.schema.json` | P1 | electoral | `candidatos-lista.json` |
| `cierre-solicitud.schema.json` | P6 | reconciliation | `cierre-solicitud.json` |
| `cierre-sufragio-solicitud.schema.json` | P2 | identity-jrv | `cierre-sufragio-solicitud.json` |
| `circunscripciones-alta.schema.json` | P1 | electoral | `circunscripciones-alta.json` |
| `circunscripciones-item.schema.json` | P1 | electoral | `circunscripciones-item.json` |
| `circunscripciones-lista.schema.json` | P1 | electoral | `circunscripciones-lista.json` |
| `clave-publica-jrv.schema.json` | P2 | identity-jrv | `clave-publica-jrv001.json` |
| `common.schema.json` | P8 (con P2) | — | — |
| `conciliacion-solicitud.schema.json` | P6 | reconciliation | `conciliacion-solicitud.json` |
| `conciliacion.schema.json` | P6 | reconciliation | `conciliacion-jrv002-observada.json`, `conciliacion.json` |
| `constancia.schema.json` | P2 | identity-jrv | `constancia.json` |
| `conteo-control.schema.json` | P3 | ballot | `conteo-control.json` |
| `coordinador-alta.schema.json` | P2 | identity-jrv | `coordinador-alta.json` |
| `coordinador.schema.json` | P2 | identity-jrv | `coordinador.json` |
| `correccion-solicitud.schema.json` | P6 | reconciliation | `correccion-solicitud.json` |
| `dignidades-alta.schema.json` | P1 | electoral | `dignidades-alta.json` |
| `dignidades-item.schema.json` | P1 | electoral | `dignidades-item.json` |
| `dignidades-lista.schema.json` | P1 | electoral | `dignidades-lista.json` |
| `error.schema.json` | P8 (con P2) | — | `error-cierre-bloqueado.json`, `error-urna-credencial-canjeada.json`, `error-urna-firma-invalida.json`, `error-no-autorizado.json`, `error-dependencia.json` |
| `estadisticas.schema.json` | P2 | identity-jrv | `estadisticas.json` |
| `estado-cambio.schema.json` | P1 | electoral | `estado-cambio.json` |
| `estado-conciliacion.schema.json` | P6 | reconciliation | `estado-conciliacion.json` |
| `evaluacion-ocr.schema.json` | P5 | ocr | `evaluacion-ocr.json` |
| `evento-jrv-cerrada-definitiva.schema.json` | P6 | reconciliation, results | `evento-jrv001.json`, `evento-jrv002.json` |
| `evento-recibido.schema.json` | P7 | results | `evento-recibido.json`, `evento-duplicado.json` |
| `eventos-lista.schema.json` | P6 | reconciliation | `eventos-lista.json` |
| `firma-request.schema.json` | P2 | identity-jrv | `firma-request.json` |
| `firma-response.schema.json` | P2 | identity-jrv | `firma-response.json` |
| `firmas-solicitud.schema.json` | P4 | acta | `firmas-solicitud.json` |
| `habilitacion-request.schema.json` | P2 | identity-jrv | `habilitacion-request.json` |
| `habilitacion-response.schema.json` | P2 | identity-jrv | `habilitacion-response.json` |
| `incidente-alta.schema.json` | P2 | identity-jrv | `incidente-alta.json` |
| `incidente-resolucion-solicitud.schema.json` | P2 | identity-jrv | `incidente-resolucion-solicitud.json` |
| `incidente.schema.json` | P2 | identity-jrv | `incidente.json` |
| `incidentes-lista.schema.json` | P2 | identity-jrv | `incidentes-lista.json` |
| `inscripcion-alta.schema.json` | P1 | electoral | `inscripcion-alta.json` |
| `inscripcion-estado-solicitud.schema.json` | P1 | electoral | `inscripcion-estado-solicitud.json` |
| `inscripcion.schema.json` | P1 | electoral | `inscripcion.json` |
| `inscripciones-lista.schema.json` | P1 | electoral | `inscripciones-lista.json` |
| `instalacion-solicitud.schema.json` | P2 | identity-jrv | `instalacion-solicitud.json` |
| `jrv-alta.schema.json` | P1 | electoral | `jrv-alta.json` |
| `jrv-aplicables.schema.json` | P1 | electoral | `jrv-aplicables.json` |
| `jrv-estado.schema.json` | P2 | identity-jrv | `jrv-estado.json` |
| `jrv-item.schema.json` | P1 | electoral | `jrv-item.json` |
| `jrv-lista.schema.json` | P1 | electoral | `jrv-lista.json` |
| `jwt-servicio.schema.json` | P8 (con P2) | — | `jwt-claims-servicio.json` |
| `jwt-usuario.schema.json` | P8 (con P2) | — | `jwt-claims-presidente.json`, `jwt-claims-admin.json` |
| `layout.schema.json` | P4 | acta | `layout.json` |
| `lectura-aceptada.schema.json` | P5 | ocr | `lectura-aceptada.json` |
| `lectura-solicitud.schema.json` | P5 | ocr | `lectura-solicitud.json` |
| `lectura.schema.json` | P5 | ocr | `lectura-jrv002.json` |
| `lecturas-lista.schema.json` | P5 | ocr | `lecturas-lista.json` |
| `login-request.schema.json` | P8 (con P2) | identity-jrv | `login-request.json` |
| `login-response.schema.json` | P8 (con P2) | identity-jrv | `login-response.json` |
| `mesa-accion-solicitud.schema.json` | P1 | electoral, identity-jrv | `mesa-accion-solicitud.json` |
| `miembro-alta.schema.json` | P2 | identity-jrv | `miembro-alta.json` |
| `miembro-cambio.schema.json` | P2 | identity-jrv | `miembro-cambio.json` |
| `miembro.schema.json` | P2 | identity-jrv | `miembro.json` |
| `miembros-lista.schema.json` | P2 | identity-jrv | `miembros-lista.json` |
| `modalidades-alta.schema.json` | P1 | electoral | `modalidades-alta.json` |
| `modalidades-item.schema.json` | P1 | electoral | `modalidades-item.json` |
| `modalidades-lista.schema.json` | P1 | electoral | `modalidades-lista.json` |
| `modelo-ocr.schema.json` | P5 | ocr | `modelo-ocr.json` |
| `organizaciones-alta.schema.json` | P1 | electoral | `organizaciones-alta.json` |
| `organizaciones-item.schema.json` | P1 | electoral | `organizaciones-item.json` |
| `organizaciones-lista.schema.json` | P1 | electoral | `organizaciones-lista.json` |
| `padron-reporte.schema.json` | P2 | identity-jrv | `padron-reporte.json` |
| `papeletas-jrv.schema.json` | P1 | electoral | `papeletas-jrv001.json`, `papeletas-consulta.json`, `papeletas-seccional-guayas.json`, `papeletas-seccional-pichincha.json` |
| `plantilla-alta.schema.json` | P4 | acta | `plantilla-alta.json` |
| `plantilla.schema.json` | P4 | acta | `plantilla.json` |
| `plantillas-lista.schema.json` | P4 | acta | `plantillas-lista.json` |
| `pregunta-alta.schema.json` | P1 | electoral | `pregunta-alta.json` |
| `pregunta.schema.json` | P1 | electoral | `pregunta.json` |
| `preguntas-lista.schema.json` | P1 | electoral | `preguntas-lista.json` |
| `previsualizacion.schema.json` | P1 | electoral | `previsualizacion.json` |
| `proceso-alta.schema.json` | P1 | electoral | `proceso-alta.json` |
| `proceso-dignidades.schema.json` | P1 | electoral | `proceso-dignidades.json` |
| `proceso-estado-solicitud.schema.json` | P1 | electoral | `proceso-estado-solicitud.json` |
| `proceso-participaciones.schema.json` | P1 | electoral | `proceso-participaciones.json` |
| `proceso.schema.json` | P1 | electoral | `proceso.json` |
| `procesos-lista.schema.json` | P1 | electoral | `procesos-lista.json` |
| `publico-jrv.schema.json` | P7 | results | `publico-jrv.json` |
| `publico-procesos.schema.json` | P7 | results | `publico-procesos.json` |
| `recintos-alta.schema.json` | P1 | electoral | `recintos-alta.json` |
| `recintos-item.schema.json` | P1 | electoral | `recintos-item.json` |
| `recintos-lista.schema.json` | P1 | electoral | `recintos-lista.json` |
| `reglas-alta.schema.json` | P1 | electoral | `reglas-alta.json` |
| `reglas-item.schema.json` | P1 | electoral | `reglas-item.json` |
| `reglas-lista.schema.json` | P1 | electoral | `reglas-lista.json` |
| `resolucion-extraordinaria-solicitud.schema.json` | P6 | reconciliation | `resolucion-extraordinaria-solicitud.json` |
| `resolucion-solicitud.schema.json` | P6 | reconciliation | `resolucion-solicitud.json` |
| `resultados-publicos.schema.json` | P7 | results | `resultados-parciales.json`, `resultados-consolidados.json`, `resultados-multiseleccion.json` |
| `revisiones-lista.schema.json` | P6 | reconciliation | `revisiones-lista.json` |
| `servicio-token-request.schema.json` | P8 (con P2) | identity-jrv | `servicio-token-request.json` |
| `servicio-token-response.schema.json` | P8 (con P2) | identity-jrv | `servicio-token-response.json` |
| `snapshot-solicitud.schema.json` | P3 | ballot | `snapshot-solicitud.json` |
| `snapshot.schema.json` | P3 | ballot | `snapshot-jrv001-pres.json`, `snapshot-jrv002-pres.json`, `snapshot-jrv001-asamb.json`, `snapshot-jrv002-asamb.json` |
| `snapshots-response.schema.json` | P3 | ballot | `snapshots-response.json` |
| `sufragio-request.schema.json` | P3 | ballot | `sufragio-request.json` |
| `sufragio-response.schema.json` | P3 | ballot | `sufragio-response.json` |
| `territorios-alta.schema.json` | P1 | electoral | `territorios-alta.json` |
| `territorios-item.schema.json` | P1 | electoral | `territorios-item.json` |
| `territorios-lista.schema.json` | P1 | electoral | `territorios-lista.json` |
| `tipos-dignidad-alta.schema.json` | P1 | electoral | `tipos-dignidad-alta.json` |
| `tipos-dignidad-item.schema.json` | P1 | electoral | `tipos-dignidad-item.json` |
| `tipos-dignidad-lista.schema.json` | P1 | electoral | `tipos-dignidad-lista.json` |
| `tipos-organizacion-alta.schema.json` | P1 | electoral | `tipos-organizacion-alta.json` |
| `tipos-organizacion-item.schema.json` | P1 | electoral | `tipos-organizacion-item.json` |
| `tipos-organizacion-lista.schema.json` | P1 | electoral | `tipos-organizacion-lista.json` |
| `tipos-proceso-alta.schema.json` | P1 | electoral | `tipos-proceso-alta.json` |
| `tipos-proceso-item.schema.json` | P1 | electoral | `tipos-proceso-item.json` |
| `tipos-proceso-lista.schema.json` | P1 | electoral | `tipos-proceso-lista.json` |
| `urna-vacia.schema.json` | P3 | ballot | `urna-vacia.json` |
| `verificacion-firmas-solicitud.schema.json` | P6 | reconciliation | `verificacion-firmas-solicitud.json` |
