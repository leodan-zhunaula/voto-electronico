# Quién es dueño de cada archivo

Cada quien cambia su carpeta. Lo común es de Persona 8 (con Persona 2 en autenticación): `specs/contracts/`, `specs/sistema/`, `tools/`.

| Carpeta | Dueño |
|---|---|
| `specs/servicios/electoral-service/` y `src/backend/services/electoral-service/` | P1 |
| `specs/servicios/identity-jrv-service/` y `src/backend/services/identity-jrv-service/` | P2 |
| `specs/servicios/ballot-service/` y `src/backend/services/ballot-service/` | P3 |
| `specs/servicios/acta-service/` y `src/backend/services/acta-service/` | P4 |
| `specs/servicios/ocr-service/` y `src/backend/services/ocr-service/` | P5 |
| `specs/servicios/assistant-service/` y `src/backend/services/assistant-service/` | P5 |
| `specs/servicios/reconciliation-service/` y `src/backend/services/reconciliation-service/` | P6 |
| `specs/servicios/results-service/` y `src/backend/services/results-service/` | P7 |

## Schemas que usan varios servicios
Si cambias uno de estos, los otros servicios también revisan el PR.

| Schema | Carpeta | Lo usan |
|---|---|---|
| `evento-jrv-cerrada-definitiva` | `reconciliation-service` | reconciliation, results |
| `mesa-accion-solicitud` | `electoral-service` | electoral, identity-jrv |
