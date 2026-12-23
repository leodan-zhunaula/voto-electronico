# Datos de identity-jrv-service (DRAFT)

- **v1.6:** usuarios, padron_electores, jrv_estado PK(proceso_id, jrv_id), habilitaciones (`expira_en` NULL, `hash_mensaje` hasta el cierre), incidentes, auditoria_operativa
- **Ajustes propuestos:** Nuevas: miembros_jrv, coordinadores, claves_firma(proceso_id, jrv_id, kid, ruta de clave), servicios(nombre, secreto_hash), idempotency_keys

Sin claves foráneas hacia otros servicios. Diagrama en ../ARQUITECTURA.md.
