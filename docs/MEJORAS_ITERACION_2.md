# Mejoras para la iteración 2

**Estado:** propuesta. No se implementa sin autorización de Persona 8. Ninguna sustituye las decisiones pendientes del PR #1.

Prioridad: 1 antes que 3. Impacto: lo que mejora. Riesgo: lo que puede pasar si no se hace.

| # | Prioridad | Mejora | Impacto | Riesgo | Responsable | Depende de |
|---|---|---|---|---|---|---|
| 1 | 1 | CI con `pytest` y PostgreSQL desechable; dependencias de prueba declaradas | Alto | Alto: una regresión de concurrencia pasa sin aviso | P8 | — |
| 2 | 1 | Integración entre servicios reales (T-01 a T-33), con firma RSA ciega | Alto | Alto: hoy solo se prueba SQL de referencia | P2, P3, P8 | Servicios implementados |
| 3 | 1 | Límites de cabina probados detrás del proxy real (origen y bloqueo global) | Alto | Alto: cabinas bloqueadas o límite eludido | P2, P8 | `docker-compose.yml`, decisión de límites |
| 4 | 1 | Observabilidad sin vínculo: sin series por mesa de firmas ni de votos con la mesa abierta, sin códigos, cuerpos ni direcciones | Alto | Alto: comparar horas de métricas relacionaría elector y voto. Definir antes de implementar `/metrics` | P8, P2, P3 | — |
| 5 | 1 | Roles de base de datos de `ballot` e `identity` (quién puede `TRUNCATE`) y ajustes de registro | Alto | Alto: permisos de más | P2, P3 | Despliegue |
| 6 | 2 | Fallos de red entre `identity` y `ballot`: tiempos de espera, respuestas perdidas y reinicios | Alto | Medio: mesas detenidas en cierre en curso | P2, P3 | Servicios |
| 7 | 2 | Procedimiento para una mesa que queda en cierre en curso sin salida | Medio | Medio: intervención improvisada en la base | P8, P2 | ADR-011 decidido |
| 8 | 2 | Límites compartidos entre varias instancias de `identity` | Medio | Medio: los límites se multiplican | P2 | Solo si se despliega más de una |
| 9 | 2 | Cómo obtiene cada servicio el recinto de una mesa para el ámbito del coordinador | Medio | Medio: comprobación omitida | P2, P1 | — |
| 10 | 2 | Usuarios reales en `CODEOWNERS` y revisión obligatoria en `main` | Medio | Medio: merge sin revisión | P8 | Colaboradores agregados |
| 11 | 3 | Longitud de `mensaje_cegado` en el schema | Bajo | Bajo: el servicio ya debe responder 422 | P2 | — |
| 12 | 3 | Ejemplos de estado: `reconciliation` devuelve `OBSERVADA` tras resolver o verificar; `electoral`, `BORRADOR` tras publicar | Bajo | Bajo: confunde a quien implementa | P6, P1 | — |
