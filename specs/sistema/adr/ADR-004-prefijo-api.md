# ADR-004: Prefijo /api/v1 y exposición

- **Estado:** `IN_REVIEW`
- **Contexto:** Riesgo de prefijo duplicado y rutas repetidas entre servicios.
- **Decisión:** `servers.url: /api/v1`, rutas v1.6 y base pública por servicio (decididas por Persona 8), servida por Nginx (N21).
- **Consecuencias:** No se renombran rutas.
