# Ficha Persona 5 — ocr-service

**Responsable:** Persona 5 · **Estado:** `DRAFT`

## 1. Propósito y límites
Motor de IA que lee las actas (RF-50 a 57). Extrae y alerta; no determina votos, no completa datos, no certifica firmas ni aprueba.

## 2. Propietario de datos
Lecturas y su salida inmutable. Ver `datos.md` en la carpeta del servicio.

## 3. Consumidores y proveedores
Consume I11. Provee I10, I14. Ver DEPENDENCY_MATRIX.md.

## 4. Endpoints
Contrato: `specs/servicios/ocr-service/openapi.yaml`.

| Método | Ruta | Quién | Request | Response | Origen |
|---|---|---|---|---|---|
| POST | `/lecturas` | PRESIDENTE_JRV, SECRETARIO_JRV, REVISOR | lectura-solicitud | lectura-aceptada | v1.6 |
| GET | `/lecturas/{id}` | PRESIDENTE_JRV, SECRETARIO_JRV, REVISOR, AUDITOR, svc:reconciliation-service | — | lectura | v1.6 |
| GET | `/modelo` | REVISOR, AUDITOR, ADMIN_ELECTORAL | — | modelo-ocr | **nueva** |
| GET | `/evaluaciones` | REVISOR, AUDITOR, ADMIN_ELECTORAL | — | evaluacion-ocr | **nueva** |
| GET | `/lecturas` | PRESIDENTE_JRV, SECRETARIO_JRV, REVISOR, AUDITOR, svc:reconciliation-service | — | lecturas-lista | v1.6 |

## 5. Requests y responses
Ejemplos en `examples/` de esta carpeta (los comunes, en `specs/contracts/examples/`): `lectura-aceptada.json`, `lectura-jrv002.json`. Los schemas son propuesta: ajústalos por PR.

## 6. Schemas
`evaluacion-ocr`, `lectura`, `lectura-aceptada`, `lectura-solicitud`, `lecturas-lista`, `modelo-ocr`

## 7. Estados y transiciones
ESTADOS.md sección 7.

## 8. Reglas de negocio
Preprocesar y conservar el original; extraer los campos de RF-52; LEGIBLE ≥ 0,85, INCIERTO < 0,85, AUSENTE sin inventar; QR solo como ayuda; versión y parámetros fijos; alertas en `alertas`. Ver IA_REVISION.md.

## 9. Roles y permisos
Columna «Quién» de la tabla y `x-roles` / `x-servicios` en OpenAPI. Ámbito según AUTH_CONTRACT.

## 10. Idempotencia
Por (archivo_id, archivo_version, modelo_version); `forzar_relectura` crea otra.

## 11. Eventos
Ninguno.

## 12. Errores
404, 409, 422, 503. Formato de ERROR_CONTRACT.

## 13. Seguridad y privacidad
Solo actas sintéticas.

## 14. Persistencia
Base propia en PostgreSQL; sin FKs externas.

## 15. Fallos y resiliencia
Falla → FALLIDA; la mesa queda pendiente.

## 16. Pruebas de contrato y de aceptación
CA-07 (31 en vez de 30), CA-08; evaluación sobre 50+ actas; 0 falsas aprobaciones.

## 17. Trazabilidad RF/RNF/CA
RF-50..57.

## 18. Preguntas pendientes
- [ ] Confirmar modelo y versión (2.8.1 es el ejemplo de v1.6).
- [ ] Medir exactitud; el ejemplo de evaluación no trae cifras reales.

## 19. Aprobación de consumidores
| Revisor | Fecha | Resultado |
|---|---|---|
| P4 |  |  |
| P6 |  |  |
| P8 |  |  |

## Tu entrega
- **Lee:** README, ANALISIS_INTEGRACION, specs/contracts/*.md, ESTADOS, DEPENDENCY_MATRIX y los YAML de quienes consumes.
- **Entrega:** un PR con tu OpenAPI revisado, schemas, ejemplos y esta ficha actualizada.
- **Criterio de aceptación:** el validador pasa, tus consumidores firman y no rompes el checklist.
- **Cambios a la base:** según CONTRACT_REVIEW_WORKFLOW.md; no edites contratos ajenos sin su dueño.
