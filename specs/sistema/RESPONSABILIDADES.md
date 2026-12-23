# Separación de responsabilidades

Cada dato y cada decisión tienen un solo dueño. Los demás leen por API.

| Servicio | Único dueño de | Decide | No hace |
|---|---|---|---|
| electoral (P1) | catálogos, procesos, papeletas | qué se vota y dónde | padrón, votos, resultados |
| identity-jrv (P2) | padrón, miembros, estado operativo de mesa, incidentes, clave de firma | quién puede votar; instalar, abrir, cerrar sufragio | conocer el contenido del voto |
| ballot (P3) | urna y snapshot | si un voto se acepta; el conteo | saber quién vota |
| acta (P4) | plantillas, actas, archivos | qué documento existe y su versión | cambiar cifras |
| ocr (P5) | lecturas de la IA | qué se leyó y con qué confianza | aprobar o corregir |
| reconciliation (P6) | conciliaciones, revisiones, cierre definitivo | si la mesa puede publicarse | editar urna, snapshot o actas |
| results (P7) | proyección pública | cómo se muestra | cerrar mesas o cambiar totales |
| P8 | contratos, packages, despliegue, shell web | convenciones e integración | lógica de negocio |

## Reglas de integración
- Un servicio solo escribe en su base; la mesa no tiene un estado central compartido (ver ESTADOS.md §3).
- El frontend compone la vista de la mesa consultando el estado a cada dueño.
- Las reglas se comprueban en la API del dueño, nunca en el navegador.
- Cada dependencia tiene mock en `specs/contracts/examples/`: nadie espera a otro para empezar.
