# Guía para agentes de IA

Simulación académica de voto electrónico. Empieza por `specs/CONTEXTO.md`.

## Dos fases
| Fase | Cuándo | Cómo se trabaja |
|---|---|---|
| 1. **SDD flexible** | Primeras implementaciones y cambios sobre el borrador base | Se parte de `specs/`, se ajusta lo necesario y se implementa. Sin ceremonia estricta: especificación y código pueden ir en el mismo PR |
| 2. **ODD** | El desarrollo posterior, ya con la base asentada | La ceremonia crece con el tamaño y el riesgo del cambio |

La fase 1 termina cuando la primera versión de cada servicio cumple su contrato y sus consumidores pueden usarlo. Persona 8 lo anuncia.

En las dos fases:
- `specs/` debe decir lo mismo que el código fusionado.
- Si un cambio afecta a otro servicio, avísale a su dueño en el PR.
- Cambiar límites entre servicios, privacidad o una decisión aprobada requiere un ADR en `specs/sistema/adr/` y a Persona 8.
- Los cambios de contrato se anotan en `docs/CONTRACT_CHANGELOG.md` y `python tools/validar_contratos.py` debe pasar.

Para explicar, investigar o revisar no cambies archivos. Si no sabes en qué fase está el proyecto, es la 1.

## Aportes y aprobación
- Cualquiera puede sugerir cambios y abrir PR (`feat`, `fix`, documentación, etc.).
- Persona 8, dueña del repositorio, aprueba y hace el merge.
- Todo PR pasa las pruebas mínimas (`python tools/validar_contratos.py` y `pytest tests`) y, si cambia código, trae y pasa sus propias pruebas.
- Un PR solo de documentación no necesita pruebas propias.

## Registro obligatorio para agentes
Todo trabajo que cambie archivos añade su entrada en `docs/BITACORA.md`, en el mismo PR y con el formato que está al inicio del archivo (6 líneas como máximo). No crees otros archivos para registrar trabajos. Los ADR, `CONTRACT_CHANGELOG.md` y `odd/tasks/` se enlazan, no se copian.

### Dónde se guarda cada cosa
No crees archivos de registro nuevos.

| Qué | Dónde |
|---|---|
| Qué se hizo, se probó y falta | `docs/BITACORA.md` |
| Cambios de contrato | `docs/CONTRACT_CHANGELOG.md` |
| Decisiones aprobadas | `specs/sistema/CONTRACT_DECISIONS.md` |
| El porqué de una decisión de arquitectura o privacidad | ADR en `specs/sistema/adr/` |
| Bugs, posibles fallos y decisiones sin contemplar | `docs/OBSERVACIONES.md` |
| Plan de un cambio sustancial (fase 2) | `odd/tasks/` |

## Qué leer antes de tocar un servicio
1. `specs/CONTEXTO.md` y los RF, RNF y CA del servicio en `specs/REQUISITOS.md`
2. Su carpeta `specs/servicios/<servicio>/`: `README.md`, `ficha.md`, `openapi.yaml`, `schemas/`, `examples/`, `datos.md`
3. `specs/sistema/RESPONSABILIDADES.md`, `ESTADOS.md`, `DEPENDENCY_MATRIX.md`
4. Lo común en `specs/contracts/` y los ADR en `specs/sistema/adr/`

## Fase 1: SDD flexible
1. Lee la especificación del servicio; es un borrador que puedes mejorar.
2. Implementa. Si falta o sobra algo, ajusta `specs/` en el mismo trabajo y dilo.

## Fase 2: ODD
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
