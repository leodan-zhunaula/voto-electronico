# Trazabilidad RF / RNF / CA

**Estado:** `IN_REVIEW`. «Ruta» significa que existe contrato, no que esté implementado ni probado.

## Requisitos funcionales
| RF | Dueño | Ruta del contrato | Nota |
|---|---|---|---|
| RF-01 | P1 | electoral `POST /tipos-organizacion` |  |
| RF-02 | P1 | electoral `POST /organizaciones`<br>electoral `POST /organizaciones/{id}/logotipo` |  |
| RF-03 | P1 | electoral `POST /alianzas` |  |
| RF-04 | P1 | electoral `POST /tipos-proceso` |  |
| RF-05 | P1 | electoral `POST /territorios` | La importación masiva es CSV o seed; sin ruta propia |
| RF-06 | P1 | electoral `POST /ambitos` |  |
| RF-07 | P1 | electoral `POST /circunscripciones` |  |
| RF-08 | P1 | electoral `POST /tipos-dignidad` |  |
| RF-09 | P1 | electoral `POST /dignidades` |  |
| RF-10 | P1 | electoral `POST /candidatos`<br>electoral `POST /candidatos/{id}/fotografia` |  |
| RF-11 | P1 | electoral `POST /modalidades` |  |
| RF-12 | P1 | electoral `POST /reglas` |  |
| RF-13 | P1 | electoral `POST /recintos`<br>electoral `POST /jrv` |  |
| RF-14 | P1 | electoral `GET /organizaciones`<br>electoral `PATCH /organizaciones/{id}` | Igual en los 14 catálogos |
| RF-15 | P1 | electoral `POST /procesos`<br>electoral `POST /procesos/{id}/duplicar`<br>electoral `POST /procesos/{id}/estado` |  |
| RF-16 | P1 | electoral `PUT /procesos/{id}/dignidades` |  |
| RF-17 | P1 | electoral `PUT /procesos/{id}/participaciones` |  |
| RF-18 | P1 | electoral `POST /procesos/{id}/inscripciones`<br>electoral `PATCH /procesos/{id}/inscripciones/{inscripcion_id}` |  |
| RF-19 | P1 | electoral `POST /procesos/{id}/inscripciones`<br>electoral `PATCH /procesos/{id}/inscripciones/{inscripcion_id}` |  |
| RF-20 | P1 | electoral `POST /procesos/{id}/preguntas` |  |
| RF-21 | P1 (P3 aplica reglas) | electoral `GET /procesos/{id}/papeletas`<br>ballot `POST /urna/sufragios` |  |
| RF-22 | P1 (P3 aplica reglas) | electoral `GET /procesos/{id}/papeletas`<br>ballot `POST /urna/sufragios` |  |
| RF-23 | P2 | identity-jrv `POST /procesos/{id}/padron` |  |
| RF-24 | P2 | identity-jrv `POST /jrv/{jrv_id}/miembros`<br>identity-jrv `PATCH /jrv/{jrv_id}/miembros/{miembro_id}`<br>identity-jrv `POST /recintos/{recinto_id}/coordinadores` |  |
| RF-25 | P4 | acta `POST /plantillas` |  |
| RF-26 | P1, P4 | electoral `GET /procesos/{id}/previsualizacion`<br>acta `GET /plantillas/{id}/previsualizacion` |  |
| RF-27 | P1, P4 | electoral `POST /procesos/{id}/publicar`<br>acta `PUT /plantillas/{id}` | 409 tras publicar |
| RF-28 | P2, P4 | identity-jrv `POST /jrv/{jrv_id}/instalacion`<br>ballot `GET /jrv/{jrv_id}/urna-vacia`<br>acta `POST /actas` |  |
| RF-29 | P2 | identity-jrv `POST /jrv/{jrv_id}/apertura` |  |
| RF-30 | P2 | identity-jrv `POST /jrv/{jrv_id}/habilitaciones` |  |
| RF-31 | P2, P3 | identity-jrv `POST /cabina/sesiones`<br>identity-jrv `POST /cabina/firmas` |  |
| RF-32 | P2 (cabina) | identity-jrv `POST /cabina/sesiones` | La accesibilidad es de la UI |
| RF-33 | P3 | ballot `POST /urna/sufragios` |  |
| RF-34 | P3 | ballot `POST /urna/sufragios` |  |
| RF-35 | P3 | ballot `POST /urna/sufragios` |  |
| RF-36 | P2 | identity-jrv `GET /constancias/{elector_ref}` | Limpieza de pantalla y sesión: UI |
| RF-37 | P2 | identity-jrv `POST /jrv/{jrv_id}/incidentes`<br>identity-jrv `POST /jrv/{jrv_id}/incidentes/{incidente_id}/resoluciones` | Recuperación de firma: N8 |
| RF-38 | P2 | identity-jrv `GET /jrv/{jrv_id}/estadisticas` |  |
| RF-39 | P2, P3 | identity-jrv `POST /jrv/{jrv_id}/cierre-sufragio`<br>ballot `POST /jrv/{jrv_id}/snapshots` | Política en ESTADOS.md |
| RF-40 | P3 | ballot `POST /jrv/{jrv_id}/snapshots`<br>ballot `GET /jrv/{jrv_id}/escrutinio/{papeleta_id}` |  |
| RF-41 | P3 | ballot `POST /jrv/{jrv_id}/snapshots`<br>ballot `GET /jrv/{jrv_id}/escrutinio/{papeleta_id}` |  |
| RF-42 | P3 | ballot `POST /jrv/{jrv_id}/snapshots`<br>ballot `GET /jrv/{jrv_id}/escrutinio/{papeleta_id}` |  |
| RF-43 | P4 | acta `POST /actas`<br>acta `GET /actas/{id}/pdf` |  |
| RF-44 | P4 | acta `POST /actas`<br>acta `GET /actas/{id}/pdf` |  |
| RF-45 | P4 | acta `POST /actas/{id}/firmas` |  |
| RF-46 | P4 | acta `POST /actas/{id}/archivos` |  |
| RF-47 | P4 | acta `POST /actas/{id}/archivos` |  |
| RF-48 | P4 | acta `GET /actas/{id}/archivos`<br>acta `GET /actas/{id}/pdf` |  |
| RF-49 | P4, P6 | reconciliation `POST /jrv/{jrv_id}/cierre-definitivo` |  |
| RF-50 | P5 | ocr `POST /lecturas`<br>ocr `GET /lecturas/{id}`<br>ocr `GET /modelo` |  |
| RF-51 | P5 | ocr `POST /lecturas`<br>ocr `GET /lecturas/{id}`<br>ocr `GET /modelo` |  |
| RF-52 | P5 | ocr `POST /lecturas`<br>ocr `GET /lecturas/{id}`<br>ocr `GET /modelo` |  |
| RF-53 | P5 | ocr `POST /lecturas`<br>ocr `GET /lecturas/{id}`<br>ocr `GET /modelo` |  |
| RF-54 | P6 | reconciliation `POST /conciliaciones` |  |
| RF-55 | P5, P6 | ocr `GET /lecturas/{id}`<br>reconciliation `GET /revisiones` |  |
| RF-56 | P6 | reconciliation `POST /conciliaciones/{id}/verificacion-firmas` |  |
| RF-57 | P5 | ocr `GET /modelo`<br>ocr `POST /lecturas`<br>ocr `GET /evaluaciones` |  |
| RF-58 | P6 | reconciliation `POST /conciliaciones`<br>reconciliation `GET /revisiones` |  |
| RF-59 | P6 | reconciliation `POST /conciliaciones`<br>reconciliation `GET /revisiones` |  |
| RF-60 | P6 | reconciliation `POST /conciliaciones`<br>reconciliation `GET /revisiones` |  |
| RF-61 | P6 | reconciliation `GET /conciliaciones/{id}`<br>reconciliation `POST /conciliaciones/{id}/correcciones` | Vista lado a lado: UI |
| RF-62 | P4, P6 | acta `POST /actas/{id}/archivos`<br>reconciliation `POST /revisiones/{id}/resoluciones` |  |
| RF-63 | P6 | reconciliation `POST /revisiones/{id}/resoluciones` |  |
| RF-64 | P6 | reconciliation `POST /jrv/{jrv_id}/cierre-definitivo` |  |
| RF-65 | P6 | reconciliation `POST /jrv/{jrv_id}/cierre-definitivo` |  |
| RF-66 | P7 | results `POST /eventos` |  |
| RF-67 | P7 | results `POST /eventos` |  |
| RF-68 | P7 | results `GET /publico/resultados` |  |
| RF-69 | P7 | results `GET /publico/resultados` |  |
| RF-70 | P7 | results `GET /publico/resultados` |  |
| RF-71 | P7, P4 | results `GET /publico/jrv/{jrv_id}`<br>results `GET /publico/jrv/{jrv_id}/actas/{acta_id}` |  |
| RF-72 | P7 | results `GET /publico/resultados` | Actualización sin recargar y etiqueta: UI |
| RF-73 | P7 | results `GET /publico/resultados` | Actualización sin recargar y etiqueta: UI |
| RF-74 | P7, P6 | reconciliation `GET /eventos`<br>reconciliation `POST /jrv/{jrv_id}/resoluciones-extraordinarias` |  |

## No funcionales
| RNF | Dueño | Dónde se atiende |
|---|---|---|
| RNF-01 | P8 | AUTH_CONTRACT |
| RNF-02 | P8 | API_CONTRACT; TLS en despliegue |
| RNF-03 | P3, P8 | ADR-001, AUDIT_CONTRACT |
| RNF-04 | P8 | Volúmenes y outbox; requiere docker-compose |
| RNF-05 | todos | AUDIT_CONTRACT, hashes |
| RNF-06 | dueños de UI | Se prueba en la UI |
| RNF-07 | P2 | Se prueba en la UI |
| RNF-08 | todos | IDEMPOTENCY_CONTRACT, DEPENDENCY_MATRIX |
| RNF-09 | P8, todos | /health y /metrics (`http_conventions`) |
| RNF-10 | P8 | README, validador; faltan compose y seeds |

## Criterios de aceptación (sec. 15): pruebas pendientes de ejecutar
| CA | Dueño | Resultado exigido |
|---|---|---|
| CA-01 | P1 | Tres procesos sin cambiar código, con multiselección |
| CA-02 | P2 | Otra JRV rechazada; sin doble habilitación |
| CA-03 | P3, P8 | Sin vínculo en BD, API y logs |
| CA-04 | P3 | Repetir no duplica |
| CA-05 | P3 | Snapshot recalculado idéntico |
| CA-06 | P4, P5, P6, P7 | JRV 001 firmada, cargada, leída, conciliada, publicada |
| CA-07 | P5, P6 | 31 en vez de 30: revisión y no publicación |
| CA-08 | P4, P6 | Firma ausente, escaneo incompleto o baja confianza bloquea |
| CA-09 | P6 | Recaptura y validación independiente cierran JRV 002 |
| CA-10 | P7, P8 | Reinicio y evento doble: 140 |
| CA-11 | todos | Acciones no autorizadas y conteo previo denegados |
| CA-12 | P7 | Filtros, porcentajes y avance |
| CA-13 | P1 | Catálogos desde mantenedores |
| CA-14 | P1 | Candidatura inválida no llega a papeleta |
| CA-15 | P1 | Papeletas según territorio |
| CA-16 | P1 | Sin cambios tras abrir |
