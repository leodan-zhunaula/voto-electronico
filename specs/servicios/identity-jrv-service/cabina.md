# Cabina: cómo se muestran las papeletas (DRAFT)

Responsable: Persona 2. Base: boceto de P8 del 2026-12-26. Reglas: ADR-010 §8.

## Recorrido del votante
1. **En la mesa:** presenta su documento (identificador ficticio), un miembro de la JRV lo valida en el padrón y el votante firma. Esa firma es física: el sistema no la guarda.
2. **Código:** la mesa genera un código de 6 dígitos con 180 s para ingresarlo en la cabina. Si vence, el votante pide otro.
3. **Ingreso:** la cabina valida el código y de inmediato, sin que el votante haga nada más, pide la firma ciega (`/cabina/sesiones` y `/cabina/firmas` seguidas). Las papeletas se muestran solo con la firma recibida.
4. **Votación:** desde ahí **no hay límite de tiempo**: la cabina no muestra cuenta regresiva ni cierra la sesión por inactividad.
5. **Revisión y confirmación:** se envían todas las papeletas juntas.

## Encabezado
| Dato | Campo de `configuracion` (respuesta de `/cabina/sesiones`) |
|---|---|
| Proceso | `presentacion.proceso_nombre` |
| Recinto o unidad educativa | `presentacion.recinto_nombre` |
| Mesa | `jrv_id` |
| Territorio de cada papeleta | `papeletas[].circunscripcion_nombre` |

La cabina no traduce códigos de territorio ni consulta otros servicios para estos textos. Antes de ingresar el código aún no los tiene: en esa pantalla se muestran solo si el equipo los recibe por configuración de despliegue.

## Pantalla de una papeleta
| Zona | Contenido |
|---|---|
| Principal | La papeleta: título y opciones en el orden configurado. Cada opción con número, logotipo, fotos, nombres y casillero |
| Lateral, arriba | Progreso: una pestaña por papeleta, con la actual resaltada |
| Lateral, centro | «Marcar como»: botones **Nulo** y **Blanco** |
| Lateral, abajo | «Información de uso (?)» |
| Pie | Botones **Atrás** y **Siguiente** |

- Binomio: una opción con dos fotos. Lista cerrada: un solo casillero para toda la lista. CPCCS: un casillero por candidatura.
- Las papeletas se muestran en el orden en que llegan. En las seccionales con CPCCS son seis: Alcaldía, Prefectura, Concejalía, CPCCS mujeres, CPCCS hombres y CPCCS pueblos y nacionalidades.
- La cantidad de pestañas sale de la configuración; no asumir un número fijo. Si no caben, «Tus papeletas» es un carrusel con botones y desplazamiento.
- Diseño neutral: todas las opciones con el mismo tamaño y jerarquía (RNF-07).

## Comportamiento, por papeleta
- **Tocar marca y desmarca:** tocar una opción sin marcar la marca; tocarla marcada la desmarca.
- **Tope (N18):** el máximo es `max_selecciones` de cada papeleta, que se configura en `electoral`. La cabina nunca deja marcar de más: no existe el exceso ni se anula por eso.
- **Papeletas de una marca** (`max_selecciones` = 1): tocar otra opción reemplaza la anterior.
- **Selección múltiple** (`max_selecciones` > 1): al llegar al máximo, las demás no se marcan; para cambiar, primero se desmarca una. La pantalla muestra cuántas van (p. ej., «2 de 3»).
- **Nulo** o **Blanco** quitan las marcas y quedan resaltados. Marcar una opción quita ese estado. El botón **Nulo** es la única forma de anular.
- **Siguiente** está siempre habilitado. Sin marca ni botón, la papeleta queda en `BLANCO` automáticamente y el resumen lo indica antes de confirmar.
- **Atrás** conserva lo elegido.
- Tras la última, pantalla de resumen con la clasificación de cada papeleta y **Confirmar voto** (RF-33). El boceto no la incluye. Desde ahí se puede volver a cualquier papeleta para cambiarla. Solo al confirmar se envían todas juntas.

## Privacidad
- Cargar todas las imágenes al abrir la sesión, nunca al elegir: una petición por opción delataría el voto.
- No guardar selecciones en `localStorage` ni en registros. Al terminar, limpiar la pantalla.

## Códigos de cabina y límites (N16, aprobado por P8; revisa P2)
- Seis dígitos generados con un generador criptográfico. Se guarda `HMAC-SHA256(secreto del servidor, código)`, nunca el código.
- **Alcance:** único en todas las mesas, porque `/cabina/sesiones` recibe solo el código. Un índice único lo garantiza; si choca, se genera otro (tras 5 intentos, `503`).
- **Vigencia (N19):** 180 s para ingresarlo. Como la cabina firma al ingresar, el plazo termina con la firma y no corre durante la votación. Un código firmado queda reservado para el reintento N8, y uno vencido hasta regenerarse; ambos se liberan al cerrar su mesa.
- **Regenerar:** solo si venció sin firma; mientras esté vigente, `409`. El código anterior deja de servir.
- **Si el código vence entre la sesión y la firma:** `/cabina/firmas` responde `409`; no se muestran papeletas y el votante pide otro código.
- **Credencial en memoria:** la cabina la conserva solo en memoria hasta confirmar. Si el equipo falla, se apaga o recarga la página, se pierde y no se reemite: el votante ya no puede votar y se registra un incidente (N19).
- **Cierre:** como votar no tiene límite, el presidente confirma las cabinas vacías (N6) antes de cerrar; un voto sin confirmar al cierre recibe `409 SUFRAGIO_CERRADO`.
- **Sesión:** `/cabina/sesiones` responde `404` a un código inexistente, vencido o ya firmado.
- **Límites** (configurables, valores iniciales), con un contador común a `/sesiones` y `/firmas` que solo cuenta fallos: 10 en 60 s por origen y 30 en 60 s en total. Al superarlos, `429 DEMASIADOS_INTENTOS` con `Retry-After`.
- **Origen detrás del proxy:** `identity` ve la dirección del proxy. Sin más, todas las cabinas serían un solo origen y 10 fallos las bloquearían a todas. El proxy **sobrescribe** `X-Forwarded-For` con la dirección del cliente e `identity` solo la acepta si la conexión viene del proxy; el puerto del servicio no se publica. Se prueba con el despliegue real antes de usarlo.
- **Bloqueo global:** 30 fallos en un minuto, propios o de un atacante, dejan a todas las mesas sin abrir sesión ni firmar hasta que pase la ventana; un código de 180 s puede vencer y hay que regenerarlo. Sostenido, detiene la votación.
- **Una sola instancia en v1:** con varias, los contadores en memoria multiplican los límites.
- **Privacidad:** los contadores viven en memoria. No se registran códigos, cuerpos, direcciones ni identidad de `/cabina/*`, ni junto con horas.
- **Límite conocido:** con 20 códigos vigentes y 30 fallos por minuto sostenidos 10 horas, se esperan 0,36 aciertos al azar. El despliegue restringe `/cabina/*` a la red de las cabinas. El límite total permite a un atacante bloquear las cabinas.

## Imágenes
- Las URL llegan en la respuesta de `POST /cabina/sesiones`, así que la cabina solo las pide después de validar el código.
- Se descargan de `GET /archivos/{archivo_id}` (`electoral-service`, solo lectura). La ruta es pública: son imágenes sin información sensible y `electoral` no comprueba el código.
- El JSON trae `/archivos/{archivo_id}`. La cabina antepone la base de `electoral` (`NEXT_PUBLIC_ELECTORAL_BASE`, p. ej. `/svc/electoral/api/v1`) concatenando texto (API_CONTRACT).
- `archivo_id` no cambia de contenido: la caché del navegador las reutiliza con el siguiente elector. La primera descarga es la única que tarda.
