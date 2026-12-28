# Arquitectura y datos

Versiones, puertos, proxy, variables, paquetes, migraciones y datos ficticios: [`BASE_TECNICA.md`](BASE_TECNICA.md).

```mermaid
flowchart LR
  FE[Next.js] --> E[electoral] & I[identity-jrv] & B[ballot] & A[acta] & O[ocr IA] & C[reconciliation] & R[results]
  I --> E
  I <--> B
  B --> E
  A --> E & I & B
  O --> A
  C --> B & A & O & E & I
  C -- evento outbox --> R
  R --> E & C & A
  subgraph red_urna [red interna]
    UDB[(db-urna)]
  end
  B --> UDB
```

## Modelos de datos (propuesta resumida)

Faltan columnas, PK y FK por servicio. El SQL de referencia de `identity` y de la urna está en `src/backend/db/`.

```mermaid
erDiagram
  PROCESO ||--o{ INSCRIPCION : tiene
  PROCESO ||--o{ PREGUNTA : tiene
  PROCESO ||--o{ JRV : configura
  RECINTO ||--o{ JRV : aloja
  INSCRIPCION }o--o{ CANDIDATO : integra
```
*electoral*

```mermaid
erDiagram
  PADRON_ELECTOR ||--o| HABILITACION : recibe
  JRV_ESTADO ||--o{ PADRON_ELECTOR : asigna
  JRV_ESTADO ||--o{ MIEMBRO_JRV : acredita
  JRV_ESTADO ||--o{ INCIDENTE : registra
```
*identity-jrv*

```mermaid
erDiagram
  CREDENCIAL_CANJEADA { string hash_token }
  PAPELETA { uuid id }
  VOTO { uuid id }
  MESA_CONFIG { string kid }
  SNAPSHOT { string hash }
  JRV_CERRADA { string jrv_id }
```
*ballot: sin relaciones entre credencial, papeleta y voto*

```mermaid
erDiagram
  PLANTILLA ||--o{ ACTA : genera
  ACTA ||--o{ ARCHIVO : versiona
  ACTA ||--o{ FIRMANTE : registra
```
*acta*

```mermaid
erDiagram
  LECTURA { string lectura_id }
```
*ocr*

```mermaid
erDiagram
  CONCILIACION ||--o{ REVISION : abre
  CONCILIACION ||--o{ CORRECCION : conserva
  CIERRE_JRV ||--|| OUTBOX : publica
```
*reconciliation*

```mermaid
erDiagram
  EVENTO_PROCESADO ||--o{ RESULTADO_JRV : produce
  RESULTADO_JRV ||--o{ RESULTADO_OPCION : detalla
```
*results*
