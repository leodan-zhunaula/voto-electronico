# Contratos compartidos

El estado de cada contrato está en [`CONTRACTS_INDEX.md`](CONTRACTS_INDEX.md).

`specs/contracts/` es la fuente única de verdad de las interfaces HTTP, schemas, eventos y ejemplos.

Reglas: todo cambio entra por PR con revisión del dueño, de los consumidores y de Persona 8. Ningún contrato pasa a `APPROVED` sin autorización de Persona 8. Sin bases compartidas, FKs cruzadas ni vínculos elector–voto.

Cada schema se define una sola vez en `schemas/`. `errors/` y `events/` son alias de las rutas que fija la Guía v1.6.
