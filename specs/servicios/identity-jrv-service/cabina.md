# Cabina: cómo se muestran las papeletas (DRAFT)

Responsable: Persona 2. Base: boceto de P8 del 2026-12-26. Reglas: ADR-010 §8.

## Pantalla de una papeleta
| Zona | Contenido |
|---|---|
| Principal | La papeleta: título y opciones en el orden configurado. Cada opción con número, logotipo, fotos, nombres y casillero |
| Lateral, arriba | Progreso: una pestaña por papeleta, con la actual resaltada |
| Lateral, centro | «Marcar como»: botones **Nulo** y **Blanco** |
| Lateral, abajo | «Información de uso (?)» |
| Pie | Botones **Atrás** y **Siguiente** |

- Binomio: una opción con dos fotos. Lista cerrada: un solo casillero para toda la lista. CPCCS: un casillero por candidatura.
- La cantidad de pestañas sale de la configuración; no asumir cuatro.
- Diseño neutral: todas las opciones con el mismo tamaño y jerarquía (RNF-07).

## Comportamiento, por papeleta
- **Nulo** o **Blanco** quitan las marcas y quedan resaltados. Marcar una opción quita ese estado.
- **Siguiente** sin marcas ni botón: `BLANCO`. Con más marcas que el máximo: aviso y `NULO` si se continúa.
- **Atrás** conserva lo elegido.
- Tras la última, pantalla de resumen con la clasificación de cada papeleta y **Confirmar voto** (RF-33). El boceto no la incluye. Solo entonces se envían todas juntas.

## Privacidad
- Cargar todas las imágenes al abrir la sesión, nunca al elegir: una petición por opción delataría el voto.
- No guardar selecciones en `localStorage` ni en registros. Al terminar, limpiar la pantalla.

## Imágenes
- Las URL llegan en la respuesta de `POST /cabina/sesiones`, así que la cabina solo las pide después de validar el código.
- Se descargan de `GET /archivos/{archivo_id}` (`electoral-service`, solo lectura). La ruta es pública: son imágenes sin información sensible y `electoral` no comprueba el código.
- El JSON trae `/archivos/{archivo_id}`. La cabina antepone la base de `electoral` (`NEXT_PUBLIC_ELECTORAL_BASE`, p. ej. `/svc/electoral/api/v1`) concatenando texto (API_CONTRACT).
- `archivo_id` no cambia de contenido: la caché del navegador las reutiliza con el siguiente elector. La primera descarga es la única que tarda.
