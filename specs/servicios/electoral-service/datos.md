# Datos de electoral-service (DRAFT)

- **v1.6:** organizaciones, procesos (+`codigo`), reglas, inscripciones, papeletas_config
- **Ajustes propuestos:** Faltan: recintos, jrv, territorios, circunscripciones, dignidades, candidatos, opciones, preguntas; idempotency_keys, auditoria

Sin claves foráneas hacia otros servicios. Diagrama en ../ARQUITECTURA.md.

## Columnas de partida (guía v1.7)
Borrador: su dueño lo ajusta. Si difiere de las decisiones, la ficha o los schemas, mandan estos.

```
organizaciones(id UUID PK, codigo UNIQUE, nombre, sigla, numero_lista, tipo_org_id FK, ambito_id FK, estado)
procesos(id UUID PK, tipo_proceso_id FK, nombre, periodo, estado, version INT, congelado_en TIMESTAMPTZ)
reglas(id UUID PK, codigo, version INT, min_sel INT, max_sel INT, admite_blanco BOOL, admite_nulo BOOL, estado)
inscripciones(id UUID PK, proceso_id FK, dignidad_id FK, circunscripcion_id FK, org_id FK NULL, estado)
papeletas_config(id UUID PK, proceso_id FK, circunscripcion_id FK, dignidad_id FK NULL, pregunta_id FK NULL, regla_id FK)
```
