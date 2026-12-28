# Observaciones

Registro de observaciones sobre bugs, posibles fallos o decisiones no contempladas. Cualquier integrante puede anotar una.

**Anotar no autoriza a implementar:** cada observación necesita el visto bueno de Persona 8. Un problema de seguridad que bloquea un PR se corrige en ese PR, no se deja aquí.

## Cómo anotar
Añade una fila al final, con el siguiente `M-nn`; los números no se reutilizan.
- **Tipo:** Bug, Posible fallo, Decisión no contemplada, Mejora o Mejora de proceso.
- **Prioridad:** 1 (antes) a 3 (después). **Impacto:** lo que mejora. **Riesgo:** lo que puede pasar si no se hace.
- **Estado:** Abierta, Autorizada, Hecha (con su PR) o Descartada (con el motivo).

## Lista
| ID | Tipo | Prioridad | Descripción | Impacto | Riesgo | Responsable | Depende de | Estado |
|---|---|---|---|---|---|---|---|---|
| M-01 | Posible fallo | 1 | CI con `pytest` y PostgreSQL desechable; dependencias de prueba declaradas | Alto | Alto: una regresión de concurrencia pasa sin aviso | P8 | — | Hecha (PR #4) |
| M-02 | Posible fallo | 1 | Integración entre servicios reales (T-01 a T-33), con firma RSA ciega | Alto | Alto: hoy solo se prueba SQL de referencia | P2, P3, P8 | Servicios implementados | Abierta |
| M-03 | Posible fallo | 1 | Límites de cabina probados detrás del proxy real (origen y bloqueo global) | Alto | Alto: cabinas bloqueadas o límite eludido | P2, P8 | `docker-compose.yml` (límites: N16) | Abierta |
| M-04 | Posible fallo | 1 | Observabilidad sin vínculo: sin series por mesa de firmas ni de votos con la mesa abierta, sin códigos, cuerpos ni direcciones | Alto | Alto: comparar horas de métricas relacionaría elector y voto. Definir antes de implementar `/metrics` | P8, P2, P3 | — | Hecha (diseño, N26; comprobar al implementar) |
| M-05 | Posible fallo | 1 | Roles de base de datos de `ballot` e `identity` (quién puede `TRUNCATE`) y ajustes de registro | Alto | Alto: permisos de más | P2, P3 | Despliegue | Abierta |
| M-06 | Posible fallo | 2 | Fallos de red entre `identity` y `ballot`: tiempos de espera, respuestas perdidas y reinicios | Alto | Medio: mesas detenidas en cierre en curso | P2, P3 | Servicios | Abierta |
| M-07 | Decisión no contemplada | 2 | Procedimiento para una mesa que queda en cierre en curso sin salida | Medio | Medio: intervención improvisada en la base | P8, P2 | Revisiones de ADR-011 | Abierta |
| M-08 | Posible fallo | 2 | Límites compartidos entre varias instancias de `identity` | Medio | Medio: los límites se multiplican | P2 | Solo si se despliega más de una | Abierta |
| M-09 | Decisión no contemplada | 2 | Cómo obtiene cada servicio el recinto de una mesa para el ámbito del coordinador | Medio | Medio: comprobación omitida | P2, P1 | — | Hecha (N27; la implementa P2) |
| M-10 | Mejora de proceso | 2 | Usuarios reales en `CODEOWNERS` y revisión obligatoria en `main` | Medio | Medio: merge sin revisión | P8 | Colaboradores agregados | Abierta |
| M-11 | Mejora | 3 | Longitud de `mensaje_cegado` en el schema | Bajo | Bajo: el servicio ya debe responder 422 | P2 | — | Abierta |
| M-12 | Bug | 3 | Ejemplos de estado: `reconciliation` devuelve `OBSERVADA` tras resolver o verificar; `electoral`, `BORRADOR` tras publicar | Bajo | Bajo: confunde a quien implementa | P6, P1 | — | Hecha (PR #4) |
| M-13 | Decisión no contemplada | 2 | Selección múltiple en la cabina: P8 fijó marcar y desmarcar con tope `max_selecciones` (N18) y pidió revisarla más adelante | Medio | Medio: cambios tardíos en la cabina | P8, P2 | N18 | Abierta |
| M-14 | Posible fallo | 2 | Con la firma al ingresar (N19), un equipo que se apaga durante la votación pierde la credencial y el votante no puede votar | Medio | Medio: descuadre por cada caso. Alternativa: firmar al confirmar, con un estado nuevo en `identity` | P2, P3, P8 | N19 | Descartada (P8 acepta: el votante no vota y se registra un incidente, N19) |
| M-15 | Posible fallo | 1 | El registro de errores de Nginx puede incluir la dirección del cliente en `/cabina/*` y `/urna/*` | Alto | Alto: dirección y hora ayudarían a relacionar elector y voto | P8 | `docker-compose.yml` | Abierta |
| M-16 | Decisión no contemplada | 2 | Validación común de cuerpos contra los schemas: falta fijar si un incumplimiento es `400` o `422` | Medio | Medio: cada servicio responde distinto | P8 | — | Abierta |
| M-17 | Posible fallo | 2 | `/docs` carga Swagger UI desde un CDN: sin Internet no se ve en la defensa | Medio | Medio: entregable no visible | P8 | — | Abierta |
| M-18 | Posible fallo | 1 | Cada servicio debe filtrar listados por ámbito y llamar a `exigir_ambito` en recursos por `{id}` e ids anidados; el paquete común no lo ve | Alto | Alto: un usuario vería otra mesa | P1 a P7 | Servicios implementados | Abierta |
| M-19 | Decisión no contemplada | 3 | El token de servicio no se invalida si el destino responde 401 (p. ej. tras cambiar la clave) | Bajo | Bajo: fallos hasta 30 min | P8 | — | Abierta |
| M-20 | Decisión no contemplada | 2 | Cómo obtiene `identity` su propio token de servicio para llamar a `ballot` | Medio | Medio: llamada a sí mismo o emisor local sin definir | P2, P8 | — | Abierta |
| M-21 | Decisión no contemplada | 2 | El contexto Docker `src/backend/` no incluye `specs/`: falta decidir cómo recibe cada servicio su `openapi.yaml` para `/openapi.json` y `/docs` | Medio | Medio: Swagger no visible en despliegue | P8 | Compose | Abierta |
