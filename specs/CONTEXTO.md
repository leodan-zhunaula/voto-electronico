# Contexto del proyecto

Proyecto final de Desarrollo de Aplicaciones Web Avanzadas (DAWA). Es una **simulación académica** con datos ficticios, no un sistema oficial. Requisitos completos: [`REQUISITOS.md`](REQUISITOS.md).

## Qué construimos
Una plataforma web que administra procesos electorales en Ecuador, permite votar presencialmente en una Junta Receptora del Voto (JRV), verifica las actas firmadas y publica resultados a medida que las mesas se cierran.

## Flujo completo
1. El administrador configura catálogos, proceso, candidaturas, papeletas, padrón y JRV. Al publicar, la configuración se congela.
2. La JRV se instala y abre. Cada elector se identifica y vota en una cabina anónima.
3. El presidente cierra el sufragio y se congela el conteo (snapshot).
4. Se generan las actas, se imprimen, se firman y se cargan escaneadas.
5. La IA lee las actas y se cotejan campo por campo con el conteo.
6. Con todo conciliado y revisado, la mesa se cierra definitivamente y se publica.

## Principios que no se negocian
- El sistema no puede revelar por quién votó un elector.
- No se publica una mesa sin actas conciliadas, firmas verificadas y cierre definitivo.
- La IA extrae y alerta; no decide, completa ni aprueba.
- No se alteran votos para forzar un cierre.

## Actores
Administrador electoral, coordinador de recinto, presidente, secretario y vocales de JRV, elector, delegado, revisor electoral, auditor y ciudadanía.

## Tecnología
Python/Flask en microservicios con REST y OpenAPI, Next.js, PostgreSQL con bases aisladas y Docker Compose.

## Entregables y nota
Código, Dockerfiles, `docker-compose.yml`, `.env.example`, OpenAPI, diagramas, matriz de pruebas, actas y evaluación de la IA, y memoria técnica.

| Criterio | Puntos |
|---|---|
| Catálogos, configuración, padrón, roles y ciclo de JRV | 1,20 |
| Sufragio anónimo, integridad y privacidad | 1,50 |
| Escrutinio, actas, IA y conciliación | 2,00 |
| Resultados públicos | 0,90 |
| Microservicios, Swagger, contenedores, UX, pruebas y documentación | 1,40 |
| Exposición y defensa individual | 3,00 |

Una asociación elector–voto invalida el criterio de voto secreto. Publicar una JRV inconsistente invalida conciliación y resultados.
