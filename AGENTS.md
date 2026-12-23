# Guía para agentes de IA

Simulación académica de voto electrónico. Se trabaja con SDD: **primero la especificación, después el código**.

## Qué leer antes de tocar un servicio, en este orden
1. `specs/servicios/<servicio>.md`
2. `specs/contracts/openapi/<servicio>.yaml`, los schemas y ejemplos que usa
3. `specs/sistema/RESPONSABILIDADES.md`, `ESTADOS.md` y `DEPENDENCY_MATRIX.md`
4. Las reglas comunes en `specs/contracts/*.md` y los ADR en `specs/sistema/adr/`

## Flujo
1. Si falta algo en la especificación, proponlo como cambio a `specs/` en un PR. No lo inventes en el código.
2. Con la especificación fusionada, escribe las pruebas de contrato y de los CA.
3. Implementa en `src/services/<servicio>/` hasta que las pruebas pasen.
4. `python tools/validar_contratos.py` debe pasar.

## Límites
- Modifica solo el servicio que te asignaron y sus especificaciones.
- Nunca leas ni escribas la base de otro servicio.
- Ningún vínculo entre elector y voto: ni en datos, registros ni pruebas.
- La IA de `ocr-service` lee y alerta; no aprueba.
- Sin claves, `.env`, `.pem` ni datos personales reales.
- `IN_REVIEW` o `DRAFT` no está aprobado: si algo es dudoso, pregunta al dueño.
