# Tipos comunes

**Estado:** `APPROVED` (Persona 8) · Versión 1.0.0 · 2026-12-28

Definición ejecutable: `schemas/common.schema.json`.

| Campo | Tipo | Ejemplo | Regla |
|---|---|---|---|
| `proceso_id` | UUID v4 | 3f8c2a10-… | El texto `prc_2026_gen` de v1.6 pasa a ser `procesos.codigo` |
| `jrv_id` | código | JRV-001 | Único por proceso; clave `(proceso_id, jrv_id)` |
| `recinto_id` | código | REC-001 |  |
| `papeleta_id`, `opcion_id`, `snapshot_id`, `acta_id`, `archivo_id`, `lectura_id`, `evento_id` | identificador opaco, máx. 64 | pap_pres | Único global; nadie lo interpreta. Si incluye un código, debe seguir siendo único entre procesos |
| `habilitacion_id`, `conciliacion_id`, `revision_id`, `jti` | UUID v4 |  |  |
| fechas | ISO 8601 con zona | 2026-12-18T17:05:00-05:00 | Se mantiene `-05:00` como v1.6; comparar como instante |
| `clasificacion` | enum | VALIDO, BLANCO, NULO | Si no es VALIDO, `selecciones: []` |

## Totales
- `total` = papeletas contabilizadas = `validos` + `blancos` + `nulos`.
- `validos` cuenta papeletas; `marcas_validas` cuenta marcas (suma de `opciones[].votos`). Coinciden en uninominal.
- Denominador: `VOTOS_VALIDOS` en uninominal y `MARCAS_VALIDAS` en multiselección. Persona 1 define el catálogo de `modalidad`.

## Hash del snapshot
`sha256:` + SHA-256 del JSON canónico (RFC 8785) del snapshot **sin** `hash` ni `generado_en`, con `opciones` ordenadas por `opcion_id` (la canonicalización no ordena listas). Implementación de referencia: función `canon` en `tools/validar_contratos.py`, válida para claves ASCII y números enteros.
