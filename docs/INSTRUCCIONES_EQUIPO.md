# Instrucciones para cada responsable

Todos reciben el paquete completo y la Guía Maestra v1.7. Es un borrador: propongan cambios.

## Qué leer (en este orden)
1. `README.md`, `specs/sistema/RESPONSABILIDADES.md`, `specs/sistema/CONTRACT_DECISIONS.md`.
2. Tu ficha en `specs/servicios/` y tu `specs/contracts/openapi/<servicio>.yaml`.
3. `specs/sistema/DEPENDENCY_MATRIX.md`, `specs/sistema/ESTADOS.md` y los `specs/contracts/*.md` que te afecten.
4. Los RF y CA de tu servicio en el enunciado y en `specs/sistema/matriz-rf-rnf-pruebas.md`.

## Qué revisar y completar
- **Endpoints:** ¿cubren tus RF? ¿Sobra o falta alguno?
- **Schemas:** campos, tipos, obligatorios y valores permitidos. Son propuestas nuestras.
- **Ejemplos:** cambia los valores de relleno (`demo-…`) por datos ficticios realistas y añade casos de error.
- **Estados, reglas y errores:** condiciones de cada transición y código de error.
- **Dependencias:** ¿lo que recibes de otros te alcanza? ¿Qué haces si no responden?
- **Datos:** modelo y restricciones de tu base.
- **Pruebas:** cómo vas a demostrar cada CA.

## Qué entregar
1. Ficha actualizada, con las preguntas respondidas.
2. OpenAPI, schemas y ejemplos de tu servicio.
3. Modelo de datos en `specs/sistema/db-diagrams/`.
4. Lista de cambios pedidos a otros o a la base: qué, por qué y a quién afecta.
5. Plan de pruebas de tus RF y CA.

Todavía no se pide código.

## Se acepta cuando
- `python tools/validar_contratos.py` pasa.
- No cambias límites de dominio ni las decisiones D1–D9 y N1–N8 sin un ADR.
- Tus consumidores (matriz de dependencias) dieron su visto bueno.
- No quedan preguntas propias sin respuesta o sin fecha.

## Cómo proponer cambios
Un PR por servicio (`CONTRACT_REVIEW_WORKFLOW.md`). Si aún no hay repositorio, entrega los archivos cambiados y la lista del punto 4. No edites contratos comunes: pídelo a Persona 8.

## Por dónde empezar
| Persona | Ficha | Primero | Lo revisan |
|---|---|---|---|
| 1 | P1-electoral-service | Schema de papeletas (lo esperan P2, P3, P4, P6) | P2, P3, P4 |
| 2 | P2-identity-jrv-service | Login, tokens de servicio, clave pública | P3 |
| 3 | P3-ballot-service | Snapshot y prueba de firma ciega | P2, P4, P6 |
| 4 | P4-acta-service | Plantilla, layout.json y firmas | P5, P6 |
| 5 | P5-ocr-service (+assistant) | Lectura y evaluación de la IA | P4, P6 |
| 6 | P6-reconciliation-service | Cotejo, verificación y evento | P7, P2 |
| 7 | P7-results-service | Consumo del evento y vistas públicas | P6 |
