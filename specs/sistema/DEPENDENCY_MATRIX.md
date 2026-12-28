# Matriz de dependencias

**Estado:** `IN_REVIEW`. No hay accesos a bases ajenas.

| ID | Consumidor → proveedor | Datos / ruta | Autorización | Errores, reintento y fallback | Privacidad | Aprueban |
|---|---|---|---|---|---|---|
| I1 | identity → electoral | GET /procesos/{id}, /procesos/{id}/jrv (guarda `recinto_id` por mesa, N27) | servicio | 503: no abrir mesa ni importar | sin padrón hacia electoral | P1, P2 |
| I2 | identity → electoral (para la cabina) | GET /procesos/{id}/papeletas, con proceso, recinto y circunscripción para mostrar (N20); se entrega en /cabina/sesiones | servicio | 503: la cabina no abre | solo configuración | P1, P2 |
| I3 | ballot → electoral | mismas papeletas; las guarda en `mesas_config` al recibir urna-vacia (I19) | servicio | 503: la mesa no se instala ni abre | sin identidad | P1, P3 |
| I4 | ballot → identity | GET /jrv/{id}/clave-publica | pública, red interna | la guarda en `mesas_config` junto con las papeletas; sin clave → 503 | solo clave pública | P2, P3 |
| I5 | cabina → identity | POST /cabina/sesiones, /cabina/firmas | código de cabina | 429 con `Retry-After` (límites en `identity-jrv-service/cabina.md`) | sin X-Request-Id; no registra accesos | P2, P3 |
| I6 | cabina → ballot | POST /urna/sufragios | firma ciega | reintento idéntico | sin Authorization ni cabeceras de traza | P2, P3 |
| I7 | identity → ballot | POST /jrv/{id}/snapshots, GET conteo-control | servicio | 503 y reintentar; la mesa sigue ABIERTA con cierre en curso hasta que ballot confirme (ADR-011, N15) | solo totales | P2, P3 |
| I8 | acta → electoral | estado del proceso y papeletas; 409 al editar plantillas publicadas | servicio | 503: no generar | — | P1, P4 |
| I9 | acta → ballot | GET /jrv/{id}/escrutinio/{papeleta_id} | servicio | 404/503: no generar | solo totales | P3, P4 |
| I10 | panel de actas → ocr | POST /lecturas | usuario | 503: reintento manual | sin datos de electores | P4, P5 |
| I11 | ocr → acta | GET layout y archivo | servicio | FALLIDA | — | P4, P5 |
| I12 | reconciliation → ballot | snapshot | servicio | 503: no conciliar | solo lectura | P3, P6 |
| I13 | reconciliation → acta | GET /actas, /actas/{id} | servicio | 503 o 409 | — | P4, P6 |
| I14 | reconciliation → ocr | GET /lecturas/{id} | servicio | 503: queda pendiente | — | P5, P6 |
| I15 | reconciliation → electoral | papeletas y territorio | pública / servicio | 503: no cerrar | — | P1, P6 |
| I16 | results → reconciliation (evento) | POST /eventos; GET /eventos | servicio | reintento del outbox; replay | sin votos individuales | P6, P7 |
| I17 | results → electoral | GET /procesos, /procesos/{id}/jrv | servicio | 503: usar última copia, retraso=true | — | P1, P7 |
| I18 | results → reconciliation | GET /revisiones | servicio | 503: avance con retraso=true | — | P6, P7 |
| I19 | identity → ballot | GET /jrv/{id}/urna-vacia | servicio | 503: no instalar ni abrir | un booleano | P2, P3 |
| I20 | acta → identity | GET /jrv/{id}/miembros | servicio | 503: no generar | solo miembro_ref y rol | P2, P4 |
| I21 | reconciliation → identity | GET /jrv/{id}/estado, /incidentes, /miembros | servicio | 503: no cerrar | sin electores | P2, P6 |
| I22 | results → acta | descarga de la copia pública | servicio | 503: reintento | documento sin datos reales | P4, P7 |
| I23 | todo servicio que llama a otro → identity | POST /auth/servicio; el token se reutiliza hasta vencer | secreto de .env | 503: se conserva el token vigente | sin datos de personas | P2, P8 |
| I24 | cabina → electoral | GET /archivos/{archivo_id}, con las URL que entrega /cabina/sesiones | pública, solo lectura | 404/503: la cabina no abre la papeleta | solo imágenes públicas; se cargan todas a la vez | P1, P2 |

## Revisores
Persona 8 revisa todo.

| Interfaz | Dueño | Revisan |
|---|---|---|
| Configuración y papeletas | P1 | P2, P3, P4, P6, P7 |
| Padrón, clave y firma ciega | P2 | P3 |
| Urna y snapshot | P3 | P2, P4, P6 |
| Actas | P4 | P5, P6 |
| OCR | P5 | P4, P6 |
| Cierre definitivo y revisiones | P6 | P7 |
| Resultados | P7 | P6 |

## Ciclos
`identity ↔ ballot` es el único ciclo: clave pública en un sentido; urna vacía y cierre en el otro. Ninguno lo necesita para arrancar. Al instalar, `ballot` pide la clave a `identity` mientras `identity` espera su respuesta (N10): `identity` debe atender peticiones en paralelo, tener la clave creada antes de llamar y no retener un bloqueo que la consulta necesite. `electoral` no llama a nadie. `acta ↔ ocr` se evita porque la lectura la inicia el panel.
