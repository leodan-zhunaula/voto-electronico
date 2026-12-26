# Datos de identity-jrv-service (DRAFT)

- **v1.6:** usuarios, padron_electores, jrv_estado PK(proceso_id, jrv_id), habilitaciones (`expira_en` NULL, `hash_mensaje` hasta el cierre), incidentes, auditoria_operativa
- **Ajustes propuestos:** Nuevas: miembros_jrv, coordinadores, claves_firma(proceso_id, jrv_id, kid, ruta de clave), servicios(nombre, secreto_hash), idempotency_keys

Sin claves foráneas hacia otros servicios. Diagrama en ../ARQUITECTURA.md.
- **`participo` (constancia):** `true` si la habilitación está `FIRMADA`. Significa asistencia y participación, sin mirar el contenido. Una credencial firmada y no canjeada se reporta como `DESCUADRE_PARTICIPACION`.
- **Propuesta (ADR-010, TODO P2):** al cerrar el sufragio, reescribir `habilitaciones` en una transacción, ordenada por `elector_ref` y con el método de `urna_cierre.sql`, para no conservar el orden de las firmas.
