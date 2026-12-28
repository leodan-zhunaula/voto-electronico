# Changelog
## 1.0.0 · 2026-12-28 (aprobado por Persona 8, N29)
- `APPROVED`: `API_CONTRACT`, `COMMON_SCHEMAS`, `ERROR_CONTRACT`, `AUDIT_CONTRACT`, `common.schema.json` y `error.schema.json`. Los códigos 413, 415, 429 y 500 quedan firmes. Lo demás sigue como estaba; la etiqueta `contracts-v1.0.0` aún no se crea.

## 1.0.0-draft.6 · 2026-12-28 (corrección, pendiente de revisión de P2 y P3)
- `API_CONTRACT`: resuelta la contradicción con `cabina.md` sobre `X-Forwarded-For`. Se sobrescribe solo en `/cabina/*` hacia `identity` (N16); nunca hacia `ballot`.
- El proxy de las bases por servicio es Nginx (N21). Sin cambios de rutas ni de schemas.
- `AUTH_CONTRACT`: resultado del prototipo de firma ciega (el esquema sigue propuesto) y HTTPS obligatorio en la cabina.
- `API_CONTRACT` y `AUDIT_CONTRACT`: sin registros ni métricas en `/cabina/*` y `/urna/*` (N26); `/metrics` en la raíz y solo interno.
- Ejemplos de estado corregidos: `POST /procesos/{id}/estado` (PREPARADO), `/publicar` (HABILITADO), verificación de firmas (CONCILIADA) y resolución (PENDIENTE_VERIFICACION). Afecta a P1 y P6.

## 1.0.0-draft.5 · 2026-12-26 (reglas de cabina de P8; campos propuestos, pendientes de P1 y P2)
- `papeletas-jrv` (y con él `cabina-sesion-response` y `previsualizacion`): **obligatorios** `presentacion` {`proceso_nombre`, `recinto_nombre`} y `circunscripcion_nombre` por papeleta. Afecta a P1 (los produce) y a P2, P3, P4 y P6 (los reciben).
- Cabina: marcas hasta `max_selecciones` sin excederlo y blanco automático al pasar (N18); 180 s para ingresar y votación sin límite (N19). Sin cambios de rutas ni en `ballot`.
- Ejemplo nuevo de seis papeletas: `papeletas-seccional-cpccs-jrv011.json`.

## 1.0.0-draft.4 · 2026-12-26 (correcciones de la revisión del PR #1)
- Cierre del sufragio: el efectivo es el commit en `ballot`; `identity` declara `SUFRAGIO_CERRADO` después (ADR-011, **pendiente de aprobación**). Los `5xx` no se guardan por `Idempotency-Key`.
- Eventos: un duplicado idéntico (200) tiene precedencia sobre `VERSION_OBSOLETA` (409).
- Ejemplo de multiselección: proceso, mesas y configuración CPCCS propios. `publico-jrv`: total corregido.
- Validador: `marcas_validas` = suma por opción, límites `min`/`max` por proceso y papeleta, también en ejemplos de OpenAPI.
- `logotipo_url` y `fotografia_url`: relativas a la base de electoral, con patrón `^/archivos/…`.
- identity: una firma por habilitación; reintento N8 durante el cierre (ADR-011, propuesto); código único, `Retry-After` y regeneración solo si venció; ejemplos de estado de mesa corregidos.
- `jwt-usuario` (común): el schema exige el ámbito de cada rol (N3) y rechaza claves de más; `AUTH_CONTRACT` separa schema y middleware.
- Validador: comprueba los ejemplos incrustados en OpenAPI e informa campos de cifras ausentes u opciones repetidas.
- Urna: regla de lectura durante cierres de otras mesas (`conteo-control` y snapshots).
- ADR-011 (propuesto): fallos de `conteo-control` y de `ballot`; identity: primera firma solo `EMITIDA` con plazo vigente; límites detrás del proxy.
- Decisiones de P8: N15 (ADR-011, opción A), N16 (códigos y límites de cabina) y N17 (ámbito sin claves de más). Las menciones anteriores a ADR-011 como pendiente describen el estado previo; faltan las revisiones de P2, P3 e independiente.

## 1.0.0-draft.3 · 2026-12-26 (propuesto, pendiente de revisión de los dueños)
- Urna: opción B (`papeletas` y `votos` separadas), cierre con `TRUNCATE`, `mesas_config`, snapshots inmutables y ajustes de log (ADR-010).
- Sufragio: 422 ante papeletas repetidas, faltantes, ajenas o fuera de `min`/`max`; botones Nulo y Blanco por papeleta.
- Asambleístas: papeleta aparte `LISTA_CERRADA` de una marca; ejemplos y hashes corregidos. La multiselección se ilustra con CPCCS.
- `constancia.participo` definido.
- Decisiones N9 a N14: `GET /archivos/{archivo_id}`, carga de `mesas_config` en `urna-vacia` (503), orden de firmas en identity y `409 VERSION_OBSOLETA`.
- Revisión o aprobación de la propia acta: 403.
- `papeletas-jrv`: cada opción añade `numero_lista`, `organizacion`, `logotipo_url` y `candidatos` (RF-21).
- Eventos: 409 y 422 bloquean el outbox.
- Habilitaciones declara 503 y cierre de sufragio declara 404.
## 1.0.0-draft.2 · 2026-12-23
Correcciones frente al enunciado oficial:
- El presidente solicita el cierre definitivo; el revisor corrige y verifica firmas.
- Estados de mesa de la sección 11, repartidos por servicio.
- Firman todos los miembros actuantes; verificación humana de firmas.
- Papeletas con autenticación, entregadas a la cabina por identity; comprobación de urna vacía.
- Rutas y schemas para RF que no tenían contrato; contratos de la IA de lectura (RF-50..57).
- Trazabilidad RF/RNF/CA verificada por el validador.

## 1.0.0-draft · 2026-12-23
Respecto al borrador anterior:
- Evento de cierre vuelve a los nombres de v1.6 (D1).
- Sufragio sin `Idempotency-Key`; nuevo cierre de urna (D2, D3).
- Claves de firma separadas, tokens de servicio, parámetros JWT (D4, D6, D9).
- OpenAPI, schemas, ejemplos y mocks nuevos.
- Numeración de ADR alineada con v1.6 (001 secreto, 002 padrón).
- `PENDING_AND_RISKS.md` pasa a `ANALISIS_INTEGRACION.md`.

## 2026-12-23 · Organización del repositorio
- Cada servicio reúne su API, schemas, ejemplos y datos en `specs/servicios/<servicio>/`; cambian las rutas y los `$id`, no los campos.
- SDD flexible: la revisión depende del impacto del cambio.

- Método corregido: primero SDD flexible (primeras implementaciones y cambios sobre la base) y después ODD.
