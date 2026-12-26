# Ficha Persona 5 (opcional) — assistant-service

**Responsable:** Persona 5 (opcional) · **Estado:** `DRAFT`

## 1. Propósito y límites
Asistencia informativa. No opera el sufragio ni modifica datos. Solo tras el hito OCR de semana 3.

## 2. Propietario de datos
Ninguno obligatorio. Ver `datos.md` en la carpeta del servicio.

## 3. Consumidores y proveedores
Solo APIs públicas de electoral y results. Ver DEPENDENCY_MATRIX.md.

## 4. Endpoints
Contrato: `specs/servicios/assistant-service/openapi.yaml`.

| Método | Ruta | Quién | Request | Response | Origen |
|---|---|---|---|---|---|
| POST | `/asistente/preguntas` | pública | asistente-solicitud | asistente-respuesta | v1.6 |

## 5. Requests y responses
Ejemplos en `examples/` de esta carpeta (los comunes, en `specs/contracts/examples/`): `error-dependencia.json`. Los schemas son propuesta: ajústalos por PR.

## 6. Schemas
`asistente-respuesta`, `asistente-solicitud`

## 7. Estados y transiciones
No aplica.

## 8. Reglas de negocio
No recomienda candidaturas; no depende el arranque principal de `GEMINI_API_KEY`.

## 9. Roles y permisos
Columna «Quién» de la tabla y `x-roles` / `x-servicios` en OpenAPI. Ámbito según AUTH_CONTRACT.

## 10. Idempotencia
No aplica.

## 11. Eventos
Ninguno.

## 12. Errores
429, 503. Formato de ERROR_CONTRACT.

## 13. Seguridad y privacidad
No registrar datos personales ni preferencias.

## 14. Persistencia
Base propia en PostgreSQL; sin FKs externas.

## 15. Fallos y resiliencia
Su caída no afecta a nadie.

## 16. Pruebas de contrato y de aceptación
CHK-09.

## 17. Trazabilidad RF/RNF/CA
No está en el enunciado. Es opcional y no forma parte de la nota.

## 18. Preguntas pendientes
- [ ] Schema de la pregunta y respuesta.
- [ ] ¿Modo JRV necesario?

## 19. Aprobación de consumidores
| Revisor | Fecha | Resultado |
|---|---|---|
| P1 |  |  |
| P7 |  |  |
| P8 |  |  |

## Tu entrega
- **Lee:** README, ANALISIS_INTEGRACION, specs/contracts/*.md, ESTADOS, DEPENDENCY_MATRIX y los YAML de quienes consumes.
- **Entrega:** un PR con tu OpenAPI revisado, schemas, ejemplos y esta ficha actualizada.
- **Criterio de aceptación:** el validador pasa, tus consumidores firman y no rompes el checklist.
- **Cambios a la base:** según CONTRACT_REVIEW_WORKFLOW.md; no edites contratos ajenos sin su dueño.
