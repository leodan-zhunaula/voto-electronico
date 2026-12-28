# Registro de decisiones

## Decididas por Persona 8 (2026-12-23)
D1 a D9 y N1 a N8. El estado de cada contrato está en [`CONTRACTS_INDEX.md`](../contracts/CONTRACTS_INDEX.md).

| ID | Decisión |
|---|---|
| D1 | Nombres del evento de v1.6 + `evento_version`, `productor` |
| D2 | Sufragio sin `Idempotency-Key` |
| D3 | Reescritura transaccional en vez de `CLUSTER` |
| D4 | Par de firma ciega por mesa, distinto del de JWT |
| D5 | UUID de proceso, códigos de mesa, clave compuesta |
| D6 | JWT de servicio |
| D7 | Iniciador por cada paso tras el cierre |
| D8 | `detalles` es lista |
| D9 | Parámetros JWT |
| N1 | Cada servicio tiene su propia URL base |

## Exigidas por el enunciado oficial
Cierre definitivo solicitado por el presidente; estados de mesa de la sección 11; firmas de todos los miembros actuantes; verificación humana de firmas; papeletas con autenticación; comprobación de urna vacía.

## Aprobadas por Persona 8 (2026-12-23)
N1 (arriba) y N2 a N8. Cambios posteriores, por PR y ADR.

| ID | Decisión | Revisan al implementar |
|---|---|---|
| N2 | `publicar` congela la configuración; `apertura` exige proceso habilitado | P1, P2 |
| N3 | Ámbito obligatorio por rol | P2 |
| N4 | `POST /cabina/sesiones` entrega mesa, clave pública y papeletas | P2, P3 |
| N5 | Rutas nuevas marcadas `PROPUESTA_NUEVA` en OpenAPI | Dueños |
| N6 | Cierre de sufragio exige confirmar cabinas vacías | P2, P3 |
| N7 | Formato de papeletas por mesa, con territorio y dignidad | P1, P3, P4, P7 |
| N8 | Guardar `SHA-256(mensaje_cegado)` hasta el cierre para recuperar una respuesta perdida | P2, P3 |

## Aprobadas por Persona 8 (2026-12-26)
| ID | Decisión | Revisan al implementar |
|---|---|---|
| N9 | Imágenes de papeletas: `GET /archivos/{archivo_id}` en electoral, público y de solo lectura | P1, P2 |
| N10 | `ballot` carga `mesas_config` al recibir `urna-vacia` | P2, P3 |
| N11 | `identity` reescribe habilitaciones al cerrar y no guarda la hora de firma | P2 |
| N12 | Una versión antigua de evento no se aplica y se descarta | P6, P7 |
| N13 | Modalidad `LISTA_CERRADA` y datos de presentación de la papeleta | P1 |
| N14 | Correlación por un administrador de la urna con la mesa abierta: límite declarado | P3 |
| N15 | Cierre efectivo en `ballot` y reintento N8 con el cierre en curso (ADR-011, opción A) | P2, P3, independiente |
| N16 | Cabina: código de 6 dígitos; 10 fallos por origen y 30 en total por minuto; `/cabina/*` restringida a la red de las cabinas | P2 |
| N17 | `jwt-usuario` rechaza claves de `ambito` que el rol no usa | P2 y consumidores |
| N18 | Cabina: marcas hasta `max_selecciones`, sin poder excederlo; tocar marca o desmarca; solo el botón **Nulo** anula; pasar sin marcar es blanco automático, visible en el resumen. La selección múltiple queda así por ahora, a revisar | P2, P3 |
| N19 | El código vale 180 s para ingresar; la votación no tiene límite de tiempo (firma ciega al ingresar). Si el equipo falla, ese votante no vota y se registra un incidente | P2, P3 |
| N20 | El contrato entrega a la cabina los textos que muestra. Propuestos: `presentacion` y `circunscripcion_nombre` en `papeletas-jrv` | P1, P2 |

## Base técnica aprobada por Persona 8 (2026-12-28)
Detalle en [`BASE_TECNICA.md`](BASE_TECNICA.md).

| ID | Decisión | Revisan al implementar |
|---|---|---|
| N21 | Nginx delante de los servicios como proxy: controla `X-Forwarded-For`, registros y TLS | P2, P3 |
| N22 | Python 3.13, Flask 3.1, PostgreSQL 16, Node.js 26 LTS, Next.js 16.5 | Todos |
| N23 | Migraciones en SQL numerado por servicio, sin Alembic | P1 a P7 |
| N24 | Cada dueño carga los datos ficticios de su base, con identificadores comunes definidos por P8 | P1 a P7 |
| N25 | `auth_middleware` y `http_conventions` se instalan como paquetes Python locales, sin copiar código | P1 a P7 |
| N26 | Sin métricas en `/cabina/*` ni `/urna/*`; Nginx no publica `/metrics` | P2, P3 |
| N27 | `identity` guarda el `recinto_id` de cada mesa (de `GET /procesos/{id}/jrv`) para el ámbito del coordinador | P2 |
| N28 | Q6: la resolución extraordinaria la ejecuta el REVISOR y registra la autoridad como texto | P6 |
| N29 | `APPROVED`: contratos de API, tipos comunes, errores y auditoría (con `common` y `error`). Los ajustes los propone por PR el dueño de cada servicio | P1 a P7 |
| N30 | Lo transversal (middlewares, HTTP, HTTPS y demás) lo construye y mantiene P8; ningún servicio crea su propia versión | P1 a P7 |
