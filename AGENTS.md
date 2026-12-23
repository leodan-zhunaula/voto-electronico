# Guía para agentes de IA

Simulación académica de voto electrónico. Empieza por `specs/CONTEXTO.md`.

## Qué método usar
| Si vas a... | Método |
|---|---|
| Definir o cambiar comportamiento, contratos, arquitectura o documentación | **SDD** |
| Implementar o refactorizar código | **ODD** |
| Explicar, investigar o revisar | Solo lectura: no cambies archivos |

Si al implementar ves que el contrato está mal o incompleto, dilo y ajusta `specs/` según la tabla de SDD. No lo resuelvas solo en el código.

## Qué leer antes de tocar un servicio
1. `specs/CONTEXTO.md` y los RF, RNF y CA del servicio en `specs/REQUISITOS.md`
2. Su carpeta `specs/servicios/<servicio>/`: `README.md`, `ficha.md`, `openapi.yaml`, `schemas/`, `examples/`, `datos.md`
3. `specs/sistema/RESPONSABILIDADES.md`, `ESTADOS.md`, `DEPENDENCY_MATRIX.md`
4. Lo común en `specs/contracts/` y los ADR en `specs/sistema/adr/`

## SDD flexible: la especificación acompaña, no frena
La exigencia depende del impacto del cambio.

| Cambio | Cómo | Revisa |
|---|---|---|
| Menor y compatible (redacción, ejemplos, campo opcional, detalle interno) | Especificación y código en el mismo PR | El dueño |
| Afecta a otro servicio (ruta, campo obligatorio, estado, error, evento) | PR de especificación primero; luego el código | Consumidores y Persona 8 |
| Cambia límites, privacidad o una decisión aprobada | PR de especificación y ADR | Persona 8 |

- Una especificación puede empezar corta y completarse mientras se aprende.
- Se puede prototipar contra una especificación `DRAFT` o `IN_REVIEW`, sabiendo que puede cambiar.
- Lo que no vale: que código fusionado y `specs/` digan cosas distintas.
- Todo cambio de contrato se anota en `docs/CONTRACT_CHANGELOG.md` y pasa `python tools/validar_contratos.py`.

## ODD: implementación y refactor
La ceremonia crece con el tamaño y el riesgo real. Detalle en `odd/README.md`.
1. Confirma que el pedido autoriza cambios.
2. Explora el código y la especificación en proporción al cambio.
3. Pregunta solo lo que no puedas decidir con seguridad.
4. Clasifica. **Pequeño:** se puede retomar con el pedido y `git diff`, sin archivo de seguimiento. **Sustancial:** crea `odd/tasks/<servicio>-<tema>.md` antes de escribir código.
5. Prueba primero cuando haya una prueba ejecutable: falla, pasa, refactoriza. Si no, explica por qué.
6. Commits en unidades revisables (unas 400 líneas como orientación). Lo de alto riesgo, en su propio commit.
7. Cierra informando lo verificado, lo que falló o quedó pendiente y el siguiente paso.

Alto riesgo en este proyecto: voto secreto, urna y firma ciega, autenticación y permisos, estados y cierre de mesa, conciliación y publicación. Requiere una revisión independiente y la de Persona 8.

## Límites
- Modifica solo el servicio asignado y sus especificaciones.
- Nunca leas ni escribas la base de otro servicio.
- Ningún vínculo entre elector y voto: ni en datos, registros ni pruebas.
- La IA de `ocr-service` lee y alerta; no aprueba.
- Sin claves, `.env`, `.pem` ni datos personales reales.
- `IN_REVIEW` o `DRAFT` no está aprobado: si algo es dudoso, pregunta al dueño.
- No hagas push, PR ni merge sin que la persona lo pida.
