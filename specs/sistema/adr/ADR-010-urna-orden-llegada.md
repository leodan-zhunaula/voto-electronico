# ADR-010: Orden de llegada y cierre de la urna

- **Estado:** `DRAFT`. Requiere P3, revisión independiente y P8.
- **Relacionado:** ADR-001, ADR-008, D2, D3.
- **Contexto:** Quien ve pasar electores conoce su orden. No debe poder unir ese orden con votos almacenados.

## 1. Mesa abierta
- Sin consulta de escrutinio (`404`), `conteo-control` (`409`), exportación ni relectura de votos por API.
- En `ballot-service`: sin `SERIAL`, horas de voto, `sub`, `actor_id`, IP ni `X-Request-Id`.
- Las estadísticas de `identity` (habilitados, participantes) siguen permitidas (RF-38): no contienen selecciones.

## 2. Decisión sobre CLUSTER
Se mantiene D3. `CLUSTER` conserva `xmin` (comprobado en PostgreSQL 16), así que no borra el orden.

## 3. Propuesta: D3 sin DROP/RENAME
Misma idea (reescribir las tres tablas de la opción B en una transacción), pero conserva permisos, dueño y nombres de índices. Probado en PostgreSQL 16: dos cierres seguidos, un voto concurrente de otra mesa aceptado y permisos intactos.

```sql
BEGIN ISOLATION LEVEL READ COMMITTED;
LOCK TABLE credenciales_canjeadas, papeletas, votos IN ACCESS EXCLUSIVE MODE;
INSERT INTO jrv_cerradas (proceso_id, jrv_id) VALUES (:'proceso_id', :'jrv_id') ON CONFLICT DO NOTHING;

CREATE TEMP TABLE tmp_credenciales ON COMMIT DROP AS SELECT * FROM credenciales_canjeadas;
UPDATE tmp_credenciales SET huella_contenido = NULL
 WHERE proceso_id = :'proceso_id' AND jrv_id = :'jrv_id';
CREATE TEMP TABLE tmp_papeletas ON COMMIT DROP AS SELECT * FROM papeletas;
CREATE TEMP TABLE tmp_votos ON COMMIT DROP AS SELECT * FROM votos;

TRUNCATE credenciales_canjeadas, papeletas, votos;
INSERT INTO credenciales_canjeadas SELECT * FROM tmp_credenciales ORDER BY hash_token;
INSERT INTO papeletas SELECT * FROM tmp_papeletas ORDER BY id;
INSERT INTO votos SELECT * FROM tmp_votos ORDER BY id;
COMMIT;
```
- Quien ejecuta el cierre necesita `TRUNCATE`; el camino de voto no debe usar ese rol.
- El `COMMIT` de este bloque es el cierre efectivo de la mesa; la coordinación con `identity` está en ADR-011.
- Las transacciones deben ser `READ COMMITTED`: `TRUNCATE` no es seguro para lecturas con snapshot anterior.
- El snapshot se calcula después, con la mesa ya marcada como cerrada; repetir da el mismo hash.

**Lecturas de la urna** (`conteo-control`, cálculo de snapshots): transacción `READ COMMITTED` y, antes de leer, `LOCK TABLE credenciales_canjeadas, papeletas, votos IN ACCESS SHARE MODE`. El cierre de **otra** mesa usa `TRUNCATE`, que no es MVCC: una lectura con una foto anterior ve las tablas vacías, y un snapshot calculado así queda mal y es inmutable.

## 4. Opción B: papeletas y marcas sin relación (corrige B1)
Elegida por P8 el 2026-12-26; el ADR sigue en `DRAFT`.

```sql
CREATE TABLE papeletas (
  id UUID PRIMARY KEY, proceso_id UUID NOT NULL, jrv_id VARCHAR(32) NOT NULL,
  papeleta_id VARCHAR(64) NOT NULL,
  clasificacion VARCHAR(6) NOT NULL CHECK (clasificacion IN ('VALIDO','BLANCO','NULO'))
);
CREATE TABLE votos (
  id UUID PRIMARY KEY, proceso_id UUID NOT NULL, jrv_id VARCHAR(32) NOT NULL,
  papeleta_id VARCHAR(64) NOT NULL, opcion_id VARCHAR(64) NOT NULL
);
```
- Por cada papeleta: una fila en `papeletas` y una en `votos` por marca válida. `id` aleatorio (UUID v4).
- `votos` **no** referencia la fila de `papeletas`.
- `validos`, `blancos`, `nulos` salen de `papeletas`; `marcas_validas` y votos por opción, de `votos`.
- El camino de voto debe bloquear las tres tablas: ver paso 1 de `IDEMPOTENCY_CONTRACT.md`.
- Invariantes antes del snapshot, por papeleta: `validos × min ≤ marcas_validas ≤ validos × max`; cada opción `≤ validos`; `total` = credenciales canjeadas en la mesa. Si fallan, no se genera snapshot y se registra incidente.
- Coste: no se puede auditar cuántas marcas tenía cada papeleta; el máximo solo se comprueba al recibirla.

Descartada la opción A (una fila con arreglo de selecciones): conserva la combinación de cada papeleta, que puede servir de firma acordada con un comprador de votos.

## 5. Endurecimiento
Configuración: `src/backend/db/urna_postgresql.conf` (añade `wal_level = minimal` y `max_wal_senders = 0`).

| Control | Valor |
|---|---|
| `log_min_error_statement` | `panic` |
| `log_error_verbosity` | `terse` (omite `DETAIL` con la clave) |
| `log_min_messages` | `fatal` |
| `log_statement`, `track_commit_timestamp` | `none`, `off` |
| Aplicación | No registrar excepciones SQL ni cuerpos de `/urna/sufragios` |
| Proxy y servidor WSGI | Sin access log en la urna |
| `/metrics` | Sin métricas de `/urna/*` ni `/cabina/*` (N26) |
| `snapshots` | Rol de aplicación sin `UPDATE`/`DELETE` |
| Archivos temporales | Las tablas `TEMP` dejan copias en disco; el volumen de `db-urna` no se respalda ni se comparte |
| `db-urna` | Sin `archive_mode`, réplicas ni respaldos con la mesa abierta |

Con los tres primeros ajustes, la prueba del canje duplicado no dejó `hash_token` en el log. Coste: se pierde diagnóstico en `db-urna`.

## 6. Residuales (declarar en la defensa)
- **Límite aceptado por P8:** un administrador de `db-urna` con la mesa abierta puede correlacionar con `xmin` y `ctid`. Control operativo: nadie entra a la base durante la votación y no se hacen respaldos.
- WAL: cada `COMMIT` lleva hora. `CHECKPOINT` no garantiza su borrado, y `VACUUM` no lo limpia. Los archivos viejos se desenlazan, no se sobrescriben.
- `identity`: al cerrar el sufragio reescribe `habilitaciones` ordenada por `elector_ref` y nunca guarda la hora de firma. El WAL previo al cierre sigue conservando el rastro.
- La opción B separa las marcas solo en las tablas reescritas. Con la mesa abierta, `xmin` las agrupa, y el WAL y las copias previas conservan la agrupación.
- Copias temporales de las tres tablas pueden quedar recuperables en disco tras el cierre.
- Mesas con muy pocos votantes o resultado unánime.

## 7. No doble voto: dos garantías independientes
1. `identity`: `UNIQUE(proceso_id, elector_ref)`, permanente. Solo se regenera un código no firmado. Con `FIRMADA` o token perdido no hay segunda credencial.
2. `ballot`: `hash_token` como clave primaria, permanente. No depende de ninguna retención HTTP.

## 8. Reglas del sufragio
`ballot` guarda papeletas y clave pública en `mesas_config` al recibir `urna-vacia` (instalación); si no puede, responde 503 y la mesa no se instala ni abre.

Las reglas por papeleta (`min_selecciones`, `max_selecciones`, `admite_blanco`, `admite_nulo`) vienen de `electoral-service`, congeladas al abrir el proceso.

**Cabina** (clasifica antes de enviar):

| Lo que marca el elector | Se envía |
|---|---|
| Botón **Blanco**, o ninguna opción | `BLANCO`, `selecciones: []` |
| Botón **Nulo** | `NULO`, `selecciones: []` |
| Entre `min` y `max` | `VALIDO` con las marcas |

La cabina **no deja marcar más de `max`** (N18), así que solo el botón **Nulo** anula. Con `max` = 1, otra marca reemplaza la anterior; con `max` mayor, hay que desmarcar para cambiar.

Cada papeleta tiene sus botones **Nulo** y **Blanco** y se clasifica sola (pantalla en `specs/servicios/identity-jrv-service/cabina.md`): un nulo o blanco en una no afecta a las demás, que se envían y cuentan por separado. La cabina muestra la clasificación antes de confirmar, también el blanco automático de una papeleta sin marcar.

**`ballot-service`** (no confía en la cabina y no reclasifica). Responde `422 REGLA_NEGOCIO` si hay:
- una papeleta repetida, faltante o ajena a la mesa;
- un `VALIDO` con menos de `min` o más de `max` marcas;
- una opción ajena a la papeleta;
- `BLANCO` o `NULO` donde la regla no lo admite.

Un 422 rechaza el sufragio completo: no guarda nada ni consume la credencial. `BLANCO`/`NULO` con marcas y opciones repetidas ya los rechaza el schema.
