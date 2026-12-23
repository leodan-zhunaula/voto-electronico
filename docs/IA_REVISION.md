# IA para la revisión de actas (RF-50 a 57)

La IA obligatoria es el motor de `ocr-service`: extrae y señala dudas. La decisión es humana y las reglas las aplica `reconciliation-service`.

| Paso | Quién | Contrato |
|---|---|---|
| Preprocesar (orientación, dpi, recorte por layout, contraste, páginas) conservando el original | IA | `lectura.preprocesamiento` |
| Extraer campos con valor, confianza, posición y estado | IA | `lectura.campos` |
| Alertar baja confianza, ausentes, página faltante, acta ajena, firma no detectada, número ≠ letras, fallo del modelo | IA | `lectura.alertas` |
| Comparar con el snapshot | reconciliation | `POST /conciliaciones` |
| Corregir transcripción con prueba visual | operador | `/conciliaciones/{id}/correcciones` |
| Aprobar, pedir recaptura o escalar | REVISOR | `/revisiones/{id}/resoluciones` |
| Confirmar firmas físicas | REVISOR | `/conciliaciones/{id}/verificacion-firmas` |

**La IA nunca:** recibe el snapshot ni valores esperados, completa datos ilegibles, certifica firmas, aprueba o publica.

**Evaluación (sec. 9.1):** al menos 50 actas sintéticas (correctas, inclinadas, desenfocadas, baja resolución, valor alterado, incompletas); exactitud por campo numérico, documentos completamente correctos y falsas aprobaciones (debe ser 0). `GET /evaluaciones`.

El `assistant-service` no figura en el enunciado y no sustituye a este motor.
