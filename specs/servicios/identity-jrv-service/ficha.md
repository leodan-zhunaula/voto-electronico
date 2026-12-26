# Ficha Persona 2 — identity-jrv-service

**Responsable:** Persona 2 · **Estado:** `DRAFT`

## 1. Propósito y límites
Autenticación, padrón ficticio, elegibilidad, operación de la mesa y firma ciega. Nunca conoce el contenido del voto.

## 2. Propietario de datos
Usuarios, padrón, miembros y delegados, coordinadores, estado operativo de mesa, habilitaciones, incidentes y claves de firma. Ver `datos.md` en la carpeta del servicio.

## 3. Consumidores y proveedores
Consume I1, I7. Provee I4, I5 y los JWT de todo el sistema. Ver DEPENDENCY_MATRIX.md.

## 4. Endpoints
Contrato: `specs/servicios/identity-jrv-service/openapi.yaml`.

| Método | Ruta | Quién | Request | Response | Origen |
|---|---|---|---|---|---|
| POST | `/auth/login` | pública | login-request | login-response | v1.6 |
| POST | `/auth/servicio` | pública | servicio-token-request | servicio-token-response | **nueva** |
| POST | `/procesos/{id}/padron` | ADMIN_ELECTORAL | multipart | padron-reporte | v1.6 |
| POST | `/jrv/{jrv_id}/miembros` | ADMIN_ELECTORAL | miembro-alta | miembro | **nueva** |
| GET | `/jrv/{jrv_id}/miembros` | ADMIN_ELECTORAL, COORDINADOR_RECINTO, REVISOR, AUDITOR, PRESIDENTE_JRV, SECRETARIO_JRV, VOCAL_JRV, svc:acta-service, svc:reconciliation-service | — | miembros-lista | **nueva** |
| PATCH | `/jrv/{jrv_id}/miembros/{miembro_id}` | ADMIN_ELECTORAL, PRESIDENTE_JRV | miembro-cambio | miembro | **nueva** |
| POST | `/recintos/{recinto_id}/coordinadores` | ADMIN_ELECTORAL | coordinador-alta | coordinador | **nueva** |
| POST | `/jrv/{jrv_id}/instalacion` | PRESIDENTE_JRV | instalacion-solicitud | jrv-estado | v1.6 |
| POST | `/jrv/{jrv_id}/apertura` | PRESIDENTE_JRV | mesa-accion-solicitud | jrv-estado | v1.6 |
| GET | `/jrv/{jrv_id}/estado` | ADMIN_ELECTORAL, COORDINADOR_RECINTO, AUDITOR, PRESIDENTE_JRV, SECRETARIO_JRV, VOCAL_JRV, svc:reconciliation-service | — | jrv-estado | **nueva** |
| POST | `/jrv/{jrv_id}/habilitaciones` | PRESIDENTE_JRV, SECRETARIO_JRV, VOCAL_JRV | habilitacion-request | habilitacion-response | v1.6 |
| POST | `/jrv/{jrv_id}/incidentes` | PRESIDENTE_JRV, SECRETARIO_JRV, VOCAL_JRV | incidente-alta | incidente | v1.6 |
| GET | `/jrv/{jrv_id}/incidentes` | ADMIN_ELECTORAL, COORDINADOR_RECINTO, REVISOR, AUDITOR, PRESIDENTE_JRV, SECRETARIO_JRV, VOCAL_JRV, svc:reconciliation-service | — | incidentes-lista | **nueva** |
| POST | `/jrv/{jrv_id}/incidentes/{incidente_id}/resoluciones` | REVISOR, COORDINADOR_RECINTO | incidente-resolucion-solicitud | incidente | **nueva** |
| POST | `/jrv/{jrv_id}/cierre-sufragio` | PRESIDENTE_JRV | cierre-sufragio-solicitud | jrv-estado | v1.6 |
| GET | `/jrv/{jrv_id}/estadisticas` | PRESIDENTE_JRV, SECRETARIO_JRV, VOCAL_JRV, ADMIN_ELECTORAL, COORDINADOR_RECINTO, AUDITOR | — | estadisticas | v1.6 |
| GET | `/constancias/{elector_ref}` | PRESIDENTE_JRV, SECRETARIO_JRV | — | constancia | v1.6 |
| POST | `/cabina/sesiones` | pública | cabina-sesion-request | cabina-sesion-response | **nueva** |
| POST | `/cabina/firmas` | pública | firma-request | firma-response | v1.6 |
| GET | `/jrv/{jrv_id}/clave-publica` | pública | — | clave-publica-jrv | **nueva** |

## 5. Requests y responses
Ejemplos en `examples/` de esta carpeta (los comunes, en `specs/contracts/examples/`): `login-response.json`, `jwt-claims-presidente.json`, `habilitacion-response.json`, `cabina-sesion-response.json`. Los schemas son propuesta: ajústalos por PR.

## 6. Schemas
`cabina-sesion-request`, `cabina-sesion-response`, `cierre-sufragio-solicitud`, `clave-publica-jrv`, `constancia`, `coordinador`, `coordinador-alta`, `estadisticas`, `firma-request`, `firma-response`, `habilitacion-request`, `habilitacion-response`, `incidente`, `incidente-alta`, `incidente-resolucion-solicitud`, `incidentes-lista`, `instalacion-solicitud`, `jrv-estado`, `login-request`, `login-response`, `mesa-accion-solicitud`, `miembro`, `miembro-alta`, `miembro-cambio`, `miembros-lista`, `padron-reporte`, `servicio-token-request`, `servicio-token-response`

Al cerrar el sufragio se reescribe `habilitaciones` y nunca se guarda la hora de firma (ADR-010, ver `datos.md`).

## 7. Estados y transiciones
ESTADOS.md secciones 3 y 4.

## 8. Reglas de negocio
RF-23, 24, 28 a 30, 36 a 39: asignación única, sin doble habilitación, urna vacía al instalar y abrir, una credencial por habilitación, incidente por descuadre, quien resuelve no registró. Cabina: marcas hasta `max_selecciones` sin excederlo (N18), código de 180 s para ingresar y votación sin límite de tiempo (N19); detalle en `cabina.md`.

## 9. Roles y permisos
Columna «Quién» de la tabla y `x-roles` / `x-servicios` en OpenAPI. Ámbito según AUTH_CONTRACT.

## 10. Idempotencia
Excepciones: auth, habilitaciones, cabina.

## 11. Eventos
Ninguno en v1.

## 12. Errores
401, 403, 409, 422, 429, 503. Formato de ERROR_CONTRACT.

## 13. Seguridad y privacidad
No guardar mensajes ni firmas; `expira_en` NULL al firmar; sin auditoría que una elector y hora; constancia sin hora.

## 14. Persistencia
Base propia en PostgreSQL; sin FKs externas.

## 15. Fallos y resiliencia
Cierre según ADR-011 (decidido por P8; faltan revisiones). El cierre es efectivo cuando `ballot` confirma.

| Situación | Estado en identity | Respuesta | Qué se hace |
|---|---|---|---|
| `ballot` caído o sin respuesta | `ABIERTA` con `cierre_en_curso` | 503 | Repetir, también con la misma `Idempotency-Key` |
| identity cae después de que `ballot` confirmó | `ABIERTA` con `cierre_en_curso` | — | Repetir: `ballot` devuelve 200 y la mesa pasa a `SUFRAGIO_CERRADO` |
| `ballot` confirma (200 o 201) | `SUFRAGIO_CERRADO` | 200 | Reescribir `habilitaciones` |

Con `cierre_en_curso` no hay habilitaciones ni primeras firmas; el reintento N8 sigue disponible hasta `SUFRAGIO_CERRADO`. `cierre_en_curso` no se deshace.

## 16. Pruebas de contrato y de aceptación
CA-02, CA-11; elector de otra JRV rechazado; T-01, T-28, T-30 a T-32. La referencia SQL de concurrencia está en `src/backend/db/identity_schema.sql` (`tests/integration/test_identity_firma_pg.py`).

## 17. Trazabilidad RF/RNF/CA
RF-23, 24, 28..30, 36..39; UI de cabina (RF-31..35).

## 18. Preguntas pendientes
- [ ] Implementar N8 (aprobada) y validarlo con P3.
- [ ] P2 y P3: revisar ADR-011 (N15).
- [ ] P2: revisar límites y código de cabina (N16), el ámbito por rol (N17) y la firma ciega al ingresar (N19).
- [ ] Columnas y validaciones del CSV de padrón.
- [ ] Calendario y reglas de cierre.

## 19. Aprobación de consumidores
| Revisor | Fecha | Resultado |
|---|---|---|
| P3 |  |  |
| P1 |  |  |
| P4 |  |  |
| P6 |  |  |
| P8 |  |  |

## Tu entrega
- **Lee:** README, ANALISIS_INTEGRACION, specs/contracts/*.md, ESTADOS, DEPENDENCY_MATRIX y los YAML de quienes consumes.
- **Entrega:** un PR con tu OpenAPI revisado, schemas, ejemplos y esta ficha actualizada.
- **Criterio de aceptación:** el validador pasa, tus consumidores firman y no rompes el checklist.
- **Cambios a la base:** según CONTRACT_REVIEW_WORKFLOW.md; no edites contratos ajenos sin su dueño.
