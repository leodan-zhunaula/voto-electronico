# Contrato de errores

**Estado:** `IN_REVIEW` · Versión 1.0.0-draft · 2026-12-23

Único formato (`schemas/error.schema.json`), el de v1.6:

```json
{"error":{"codigo":"CIERRE_BLOQUEADO","mensaje":"...","detalles":[{"campo":"actas","motivo":"..."}],"request_id":"uuid o null"}}
```

No se usan `code`, `message`, `details` ni `requestId`. `detalles` es siempre lista. En `ballot-service` y `/cabina/*`, `request_id` es `null` y `detalles` no repite tokens ni selecciones.

| HTTP | Uso | Códigos sugeridos |
|---|---|---|
| 200 | Correcto o repetición idéntica |  |
| 201 | Creado |  |
| 202 | Aceptado, asíncrono (OCR) |  |
| 204 | Sin contenido |  |
| 400 | JSON o parámetros mal formados | SOLICITUD_INVALIDA |
| 401 | Sin token o inválido | NO_AUTENTICADO |
| 403 | Rol o ámbito; firma ciega inválida | AMBITO_NO_AUTORIZADO, FIRMA_INVALIDA |
| 404 | No existe | NO_ENCONTRADO |
| 409 | Conflicto, duplicado, cierre bloqueado | CONFLICTO_ESTADO, CIERRE_BLOQUEADO, CREDENCIAL_CANJEADA, SUFRAGIO_CERRADO, IDEMPOTENCIA_EN_CONFLICTO, VERSION_OBSOLETA |
| 413 | Archivo > 15 MB (propuesta) | ARCHIVO_GRANDE |
| 415 | MIME real no permitido (propuesta) | TIPO_NO_PERMITIDO |
| 422 | Regla de negocio | REGLA_NEGOCIO |
| 429 | Límite de intentos (propuesta) | DEMASIADOS_INTENTOS |
| 500 | Error interno, sin trazas (propuesta) | ERROR_INTERNO |
| 503 | Dependencia caída; nunca aprobar | DEPENDENCIA_NO_DISPONIBLE |
