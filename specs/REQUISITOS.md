# Requisitos del proyecto

Texto extraído del enunciado oficial "Sistema de Voto Electrónico para elecciones en Ecuador" (DAWA, diciembre de 2026). Si algo difiere, manda el enunciado. La columna **Dueño** es nuestra asignación (`P1` = Persona 1), no del enunciado.

## Catálogos (RF 01–14)
| ID | Requisito | Dueño |
|---|---|---|
| RF-01 | Tipos de organización política. Crear, consultar, editar e inactivar categorías (partido, movimiento, alianza u otra aplicable), con código, descripción y estado. | P1 |
| RF-02 | Organizaciones políticas. Registrar nombre, sigla, número de lista si aplica, logotipo, tipo, ámbito, territorio autorizado y estado; buscar y filtrar registros. Usar datos ficticios. | P1 |
| RF-03 | Alianzas. Registrar nombre, identificador, integrantes, ámbito, vigencia y estado; asociarlas al proceso en que participan, validando duplicidades e incompatibilidades configuradas. | P1 |
| RF-04 | Tipos de proceso electoral. Gestionar elecciones generales, seccionales, segunda vuelta, consulta popular, referéndum, CPCCS u otros tipos compatibles; separar el tipo de cada convocatoria concreta. | P1 |
| RF-05 | División territorial. Administrar país, provincia, cantón, parroquia y zonas; importar catálogos públicos y mantener códigos, jerarquía y estado. Contemplar territorio nacional y exterior. | P1 |
| RF-06 | Ámbitos electorales. Configurar nacional, provincial, cantonal, parroquial, distrital y exterior, entre otros; definir nivel territorial y reglas de asignación. | P1 |
| RF-07 | Circunscripciones electorales. Definir código, nombre, ámbito, vigencia y territorios integrantes. No asumir que una circunscripción equivale siempre a una sola división administrativa. | P1 |
| RF-08 | Tipos de dignidad. Mantener categorías para cargos unipersonales, binomios y órganos pluripersonales; distinguir composición del cargo de modalidad de selección de papeleta. | P1 |
| RF-09 | Dignidades. Gestionar código, nombre, tipo, ámbito permitido y estructura de puestos; incluir presidencia/vicepresidencia, asambleístas, prefecturas, alcaldías, concejalías, vocalías y CPCCS. | P1 |
| RF-10 | Candidatos. Registrar identificador ficticio, nombres, fotografía autorizada o ficticia y estado. No fijar en la persona una única dignidad, lista u organización de forma permanente. | P1 |
| RF-11 | Modalidades de candidatura y voto. Parametrizar candidatura individual, binomio, lista cerrada, selección múltiple y opciones de consulta; establecer límites y reglas de conteo por modalidad. | P1 |
| RF-12 | Reglas reutilizables. Mantener reglas versionadas de mínimo/máximo de selecciones, blancos, nulos y validación de elegibilidad. Vincular su versión al proceso y a cada papeleta. | P1 |
| RF-13 | Recintos y JRV. Administrar establecimientos, dirección, territorio, zonas y códigos de mesa; asignar capacidad y estado por proceso sin reutilizar resultados anteriores. | P1 |
| RF-14 | Integridad de catálogos. Exigir validaciones, unicidad dentro del ámbito aplicable, búsqueda, filtros, paginación, auditoría e inactivación lógica de elementos referenciados; impedir su borrado destructivo. | P1 |

## Configuración del proceso (RF 15–27)
| ID | Requisito | Dueño |
|---|---|---|
| RF-15 | Crear, duplicar y versionar procesos: tipo, denominación, período, fechas, calendario y zona horaria; mantener estados de borrador, preparado, habilitado, cerrado, conciliación y finalizado. | P1 |
| RF-16 | Configurar dignidades a elegir por proceso y circunscripción, cantidad de cargos, modalidad electoral, reglas vigentes y alcance territorial; impedir combinaciones incompatibles. | P1 |
| RF-17 | Registrar participación de organizaciones y alianzas por proceso y ámbito; validar su habilitación, vigencia y elegibilidad territorial según las reglas del caso académico. | P1 |
| RF-18 | Inscribir candidaturas y listas por proceso, dignidad y circunscripción; relacionar organización cuando corresponda, número de lista, candidatos, roles, titulares/suplentes si aplican, orden y estado; permitir candidaturas sin organización cuando la modalidad lo admita. | P1 |
| RF-19 | Gestionar estados de inscripción (borrador, en revisión, habilitada, rechazada o retirada) y motivos; validar duplicidades, completitud, conformación del binomio/lista, alcance y reglas; solo habilitadas pasan a papeleta. | P1 |
| RF-20 | Gestionar preguntas de consulta popular y referéndum con texto, opciones, orden, ámbito y reglas independientes. No modelarlas obligatoriamente como dignidades ni exigir organización política. | P1 |
| RF-21 | Generar papeletas dinámicas por proceso, circunscripción y dignidad/pregunta; incorporar candidaturas habilitadas, orden configurado, nombre, fotografía, lista/logotipo cuando aplique y condiciones de selección. | P1 (P3 aplica reglas) |
| RF-22 | Asignar reglas versionadas de selección, blancos, nulos y conteo según modalidad de papeleta. Aplicar en servidor y distinguir papeletas válidas de marcas válidas en multiselección. | P1 (P3 aplica reglas) |
| RF-23 | Importar padrón ficticio validando duplicados, elegibilidad, territorio y asignación única por proceso a una JRV; reporte de errores sin divulgar datos personales. | P2 |
| RF-24 | Asignar y acreditar miembros JRV, coordinadores y delegados por organización participante; registrar reemplazos, asistencia y observaciones. | P2 |
| RF-25 | Configurar plantillas de acta por papeleta, metadatos, reglas de conciliación, firmas requeridas, idioma y formatos de impresión; conservar versión. | P4 |
| RF-26 | Previsualizar papeletas y actas; comprobar candidaturas habilitadas, cobertura territorial, padrón, JRV y documentación antes de publicar configuración y autorizar apertura. | P1, P4 |
| RF-27 | Congelar configuración al abrir el proceso; impedir alteraciones retroactivas de candidatos, listas, reglas, circunscripciones o plantillas que afecten sufragio y escrutinio. | P1, P4 |

## Mesa y sufragio (RF 28–39)
| ID | Requisito | Dueño |
|---|---|---|
| RF-28 | Instalar JRV con miembros actuantes, credenciales, hora y novedades; comprobar urna vacía. Generar acta de instalación, imprimir, firmar y archivar escaneo. | P2, P4 |
| RF-29 | Abrir sufragio solo con proceso habilitado y JRV instalada, por el presidente autorizado; guardar evidencia de la apertura. | P2 |
| RF-30 | Buscar elector en el padrón por identificador ficticio y verificar que pertenezca a esa JRV; detectar doble participación y evitar habilitación simultánea. | P2 |
| RF-31 | Habilitar una sesión anónima de sufragio de uso único, con alcance limitado a las papeletas elegibles, sin enviar identificación personal a la urna. | P2, P3 |
| RF-32 | Mostrar papeletas responsivas, con identidad visual neutral, opciones ordenadas según configuración, navegación clara, controles táctiles y accesibilidad. | P2 (cabina) |
| RF-33 | Validar selección por papeleta en servidor, reconocer blancos/nulos y confirmar de forma explícita antes de emitir; permitir corregir antes de confirmación. | P3 |
| RF-34 | Registrar el conjunto de papeletas de una sesión de forma atómica o con garantía equivalente, sin asociarlo al elector; si falla, recuperación sin duplicidad. | P3 |
| RF-35 | Impedir doble canje de una credencial y duplicación por reintentos o concurrencia. Registrar consumo sin almacenar un vínculo con las selecciones. | P3 |
| RF-36 | Emitir constancia académica de participación desde el dominio de padrón, nunca recibo de selección. Limpiar pantalla, caché y sesión al terminar. | P2 |
| RF-37 | Gestionar incidentes: elector no habilitado, equipo detenido, sesión abandonada, expiración y pérdida de respuesta; recuperación autorizada y auditada sin reemitir voto ya aceptado. | P2 |
| RF-38 | Mantener estadísticas operativas agregadas: habilitados y participantes; no mostrar resultados por opción durante sufragio ni exponerlos por API. | P2 |
| RF-39 | Cerrar la recepción por el presidente, conforme al calendario y reglas de cierre. Resolver sesiones pendientes según política documentada; negar nuevas emisiones y congelar conteo. | P2, P3 |

## Escrutinio y actas (RF 40–49)
| ID | Requisito | Dueño |
|---|---|---|
| RF-40 | Calcular escrutinio desde los datos persistidos e inmutables de la urna para cada dignidad/pregunta. No permitir digitación libre de los totales del conteo electrónico. | P3 |
| RF-41 | Contrastar participación, papeletas emitidas y clasificación por papeleta; validar reglas y todas las opciones, incluidos ceros. En multiselección, los votos por candidato no equivalen al número de papeletas. | P3 |
| RF-42 | Crear una versión congelada del resultado de cada JRV/papeleta con hash, totales, reglas y fecha de escrutinio. Repetir el cálculo debe producir los mismos resultados. | P3 |
| RF-43 | Generar actas de escrutinio PDF por dignidad/pregunta, con metadatos completos, votos en números y letras cuando corresponda, espacios de firmas y observaciones. | P4 |
| RF-44 | Generar los tres ejemplares de referencia (T1, P1 y conocimiento público según formato aplicable) e imprimir con identificación inequívoca de acta, versión, página y copia. | P4 |
| RF-45 | Registrar miembros actuantes, recolectar firmas físicas requeridas y documentar delegados presentes que firman, que no firman o ausentes. No usar firma autogenerada. | P4 |
| RF-46 | Cargar escaneo o fotografía legible de todas las páginas/caras firmadas en PDF/JPG/PNG; conservar original, versión, hash y metadatos de carga. | P4 |
| RF-47 | Validar extensión, tamaño, tipo real, accesos y disponibilidad; aislar archivos malformados, no ejecutar contenido y evitar reemplazos destructivos. | P4 |
| RF-48 | Permitir vista previa y descarga controlada de actas, historial de versiones, folio y observaciones. El QR/código identifica documento, no demuestra autenticidad por sí solo. | P4 |
| RF-49 | Bloquear edición del conteo, regeneración ad hoc de cifras y cierre final mientras existan actas faltantes, firmas requeridas no verificadas, diferencias o incidencias pendientes. | P4, P6 |

## Motor de lectura (RF 50–57)
| ID | Requisito | Dueño |
|---|---|---|
| RF-50 | Implementar un servicio independiente de lectura de actas, con ejecución reproducible de un modelo OCR o de comprensión documental (p. ej., OCR + extracción estructurada). | P5 |
| RF-51 | Preprocesar escaneos: orientación, resolución, recorte, contraste y detección de páginas; conservar siempre el original. | P5 |
| RF-52 | Extraer campos: proceso, JRV, papeleta, folio/versión, número de sufragantes, cada opción, blancos, nulos, totales y referencias de páginas. | P5 |
| RF-53 | Devolver JSON con valor leído, confianza por campo, ubicación en documento y estado (legible, incierto, ausente). Detectar códigos/QR como ayuda, no como fuente única de cifras. | P5 |
| RF-54 | Separar OCR de validación: comparar número/letras cuando existan, casillas, sumas, identidad y cada valor con el snapshot oficial interno congelado. | P6 |
| RF-55 | Enviar a revisión toda baja confianza, página ausente, firma requerida sin verificar, valor ilegible, discrepancia, acta ajena o falla del modelo. No sustituir datos con valores esperados. | P5, P6 |
| RF-56 | Permitir revisión de evidencia visual y confirmación humana de firmas físicas, presencia y roles. La detección gráfica de una firma es solo una alerta, no prueba de identidad. | P6 |
| RF-57 | Conservar modelo/versión, parámetros, salida original, confianza, resultado de reglas y decisiones humanas. Reejecutar de forma idempotente y sin sobrescribir evidencia. | P5 |

## Conciliación (RF 58–65)
| ID | Requisito | Dueño |
|---|---|---|
| RF-58 | Comparar identificación, versión, votos por cada opción, blancos, nulos, participantes y totales con snapshot congelado y reglas de la papeleta. | P6 |
| RF-59 | Verificar aritmética y correspondencia exacta campo a campo; marcar CONCILIADA solo con legibilidad o confirmación humana documentada y verificación de firmas/páginas. | P6 |
| RF-60 | Crear caso de revisión si falta evidencia o existe diferencia; clasificar causa, responsables, observaciones y detalle esperado/leído. La JRV permanece bloqueada para publicación. | P6 |
| RF-61 | Mostrar documento original, regiones extraídas, cifras esperadas y diferencias. Permitir relectura o corrección de transcripción con prueba visual, conservando el OCR original. | P6 |
| RF-62 | Permitir nuevas versiones de documentos firmados o recaptura del mismo documento cuando proceda, sin eliminar versiones previas; requerir justificación y cadena de custodia. | P4, P6 |
| RF-63 | Exigir validación de un revisor distinto del operador. Si el documento realmente difiere del conteo, no editar votos ni forzar igualdad: escalar para revisión formal y mantener bloqueo hasta resolución admisible con evidencia. | P6 |
| RF-64 | Validar todas las actas exigidas por la configuración de la JRV y que no haya incidencias abiertas. El presidente solicita cierre definitivo; el sistema lo confirma solo si todas las reglas se cumplen. | P6 |
| RF-65 | Emitir evento único de cierre confirmado, con identificador, versión y conteos verificables. Bloquear reapertura ordinaria y rechazar intentos de cierre duplicados. | P6 |

## Publicación y tablero (RF 66–74)
| ID | Requisito | Dueño |
|---|---|---|
| RF-66 | Consumir únicamente eventos de JRV cerrada definitivamente y validar versión. Idempotencia por JRV/proceso/versión; nunca sumar una mesa dos veces. | P7 |
| RF-67 | Actualizar agregados por proceso, papeleta/dignidad, lista/opción y territorio; calcular a partir de datos conciliados. | P7 |
| RF-68 | Mostrar avance: JRV cerradas/publicadas sobre total de JRV aplicables; distinguir pendientes, en revisión y no publicadas. Mostrar actualización y cobertura. | P7 |
| RF-69 | Publicar válidos por opción, blancos, nulos, totales y porcentajes; declarar denominador y distinguir papeletas válidas de marcas válidas en multiselección. | P7 |
| RF-70 | Filtrar por proceso, dignidad y territorio; incluir alcance nacional/exterior cuando corresponda y detalle por JRV. | P7 |
| RF-71 | Permitir consulta pública por mesa y descarga controlada del ejemplar de conocimiento público, con supresión de datos personales no exigidos en la simulación. | P7, P4 |
| RF-72 | Actualizar automáticamente sin recargar la página completa; mostrar datos de última actualización y señal de atraso del servicio. | P7 |
| RF-73 | No mostrar resultados de mesas abiertas, en conciliación o revisión. Señalar resultados como parciales y no oficiales; no declarar ganadores. | P7 |
| RF-74 | Reprocesar eventos fallidos de forma segura, reconciliar proyección con snapshots cerrados y registrar cualquier resolución extraordinaria sin doble cómputo. | P7, P6 |

## No funcionales
| ID | Requisito | Dueño |
|---|---|---|
| RNF-01 | Autorización por rol y JRV en servidor, autenticación de personal, expiración de sesiones, control de intentos y secretos fuera del repositorio. | P8 |
| RNF-02 | Cifrar tránsito donde se despliegue, restringir red de datos, validar entradas, controlar CORS, limitar archivos y proteger contra inyección y acceso a otras JRV. | P8 |
| RNF-03 | Secreto y minimización: revisar esquema, logs, endpoints, rastros y UI con prueba negativa de asociación elector-voto. No usar datos personales reales. | P3, P8 |
| RNF-04 | Persistencia resistente a reinicios: probar recuperación de contenedores, conservación de votos y archivos, y replay de eventos sin duplicar. | P8 |
| RNF-05 | Auditoría de acciones administrativas y de actas; hash de documentos y snapshots; eventos y versiones no editables por operadores ordinarios. | todos |
| RNF-06 | Accesibilidad: navegación por teclado, etiquetas visibles, contraste, tamaño táctil, foco y mensajes comprensibles; prueba a 360, 768 y 1440 px. | dueños de UI |
| RNF-07 | UI de voto neutral: opciones con jerarquía homogénea, confirmación previa, salida limpia y sin información del elector anterior. No mostrar conteos anticipados. | P2 |
| RNF-08 | Tolerancia a fallos: evitar duplicados por reintentos; estado pendiente ante OCR/servicio indisponible; recuperar sin perder documentos ni publicar datos incompletos. | todos |
| RNF-09 | Observabilidad: healthchecks, métricas agregadas, alertas y bitácoras sin elecciones individuales; incluir evidencia del comportamiento ante caída. | P8, todos |
| RNF-10 | Reproducibilidad: instrucciones de arranque, semillas sintéticas, versiones de dependencias, pruebas documentadas y revisión de contratos. | P8 |

## Criterios de aceptación
| ID | Requisito | Dueño |
|---|---|---|
| CA-01 | Parametrización Tres procesos y papeletas distintas por configuración, sin cambios de código; validar una modalidad de multiselección. | P1 |
| CA-02 | Habilitación Elector de otra JRV rechazado; dos peticiones simultáneas no habilitan doble sufragio. | P2 |
| CA-03 | Voto secreto Inspección de BD, API y logs sin vínculo elector–selección; sesión limpia. | P3, P8 |
| CA-04 | Emisión Válidos, blancos y nulos; repetición de petición no duplica el sufragio. | P3 |
| CA-05 | Escrutinio Cierre bloquea votos; snapshot recalculado coincide exactamente. | P3 |
| CA-06 | Acta correcta PDF impreso, firmado, cargado, reconocido; conciliación completa y publicación JRV 001. | P4, P5, P6, P7 |
| CA-07 | Acta diversa JRV 002: A leída como 31 en vez de 30: revisión y no publicación, incluso si se compensa otro valor. | P5, P6 |
| CA-08 | Evidencia faltante Firma obligatoria ausente, escaneo incompleto o baja confianza: bloqueo. Delegado sin firma voluntaria registrada: no bloquear por ese solo hecho. | P4, P6 |
| CA-09 | Resolución Relectura/recaptura correcta y validación independiente permiten cierre de JRV 002; historial intacto. | P6 |
| CA-10 | Resiliencia Reiniciar servicios, entregar evento dos veces y comprobar resultado 140 sin duplicación. | P7, P8 |
| CA-11 | Autorización Intento de cierre no autorizado, acceso ajeno o exposición de conteo previo: denegado. | todos |
| CA-12 | Tablero Filtros y actualización progresiva, porcentajes, avance y datos de mesa verificables. | P7 |
| CA-13 | Catálogos Crear organizaciones, alianzas, tipos de dignidad, cargos, candidatos y circunscripciones desde los mantenedores; conservar referencias históricas. | P1 |
| CA-14 | Inscripciones Rechazar candidatura incompatible, duplicada, retirada o sin habilitación; comprobar que no se genera como opción de papeleta. | P1 |
| CA-15 | Ámbito electoral En dos mesas de territorios diferentes, comprobar papeletas nacionales comunes y papeletas provinciales/cantonales solo del ámbito correspondiente. | P1 |
| CA-16 | Configuración Bloquear cambios de organización, candidatura, posición, regla o territorio en la configuración publicada una vez abierto el proceso. | P1 |
