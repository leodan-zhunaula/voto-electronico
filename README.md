# Voto electrónico DAWA

Simulación académica de voto electrónico para Ecuador. **No es un sistema oficial y solo usa datos ficticios.**

**Estado:** base de contratos en borrador, para revisión del equipo. Todavía no hay código de los servicios, `docker-compose.yml` ni `db/init.sql`.

## Estructura
| Carpeta | Contenido | Quién la cambia |
|---|---|---|
| `contracts/` | Fuente única de las interfaces: OpenAPI, schemas, ejemplos, reglas comunes | Cada dueño lo suyo; lo común, Persona 8 |
| `docs/` | Guía Maestra, fichas, decisiones, estados, dependencias, ADR | Cada dueño su ficha; lo demás, Persona 8 |
| `services/` | Un microservicio por persona | Su responsable |
| `packages/` | Código transversal sin lógica de negocio | Persona 8 |
| `frontend/` | Next.js | Persona 8 y dueños de vistas |
| `db/`, `seeds/` | Esquema de la urna y datos ficticios | Persona 8 con P3 y dueños |
| `tools/` | Validador de contratos | Persona 8 |
| `entregas/` | Copia congelada del paquete enviado a revisión. **No se edita** | — |

## Equipo
| Persona | Servicio | Ficha |
|---|---|---|
| 1 | electoral-service | [ficha](docs/fichas/P1-electoral-service.md) |
| 2 | identity-jrv-service | [ficha](docs/fichas/P2-identity-jrv-service.md) |
| 3 | ballot-service | [ficha](docs/fichas/P3-ballot-service.md) |
| 4 | acta-service | [ficha](docs/fichas/P4-acta-service.md) |
| 5 | ocr-service | [ficha](docs/fichas/P5-ocr-service.md) |
| 6 | reconciliation-service | [ficha](docs/fichas/P6-reconciliation-service.md) |
| 7 | results-service | [ficha](docs/fichas/P7-results-service.md) |
| 5 | assistant-service | [ficha](docs/fichas/P5-assistant-service.md) |
| 8 | Coordinación e integración | [ficha](docs/fichas/P8-coordinacion.md) |

## Para empezar
1. Lee [`docs/INSTRUCCIONES_EQUIPO.md`](docs/INSTRUCCIONES_EQUIPO.md), [`docs/RESPONSABILIDADES.md`](docs/RESPONSABILIDADES.md) y tu ficha.
2. Instala el validador (Python 3.11 o superior):
```bash
git clone https://github.com/leodan-zhunaula/voto-electronico.git
cd voto-electronico
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r tools/requirements.txt
python tools/validar_contratos.py
```

## Cómo proponer un cambio (siempre por PR)
Nadie sube directo a `main`.

```bash
git switch main && git pull
git switch -c contract/ballot-nuevo-campo     # contract/<servicio>-<tema>
# editar, validar
python tools/validar_contratos.py
git add -A && git commit -m "contract(ballot): explicar el cambio"
git push -u origin HEAD                        # y abrir el Pull Request
```

### Si cambias tu API
En **el mismo PR**:
1. `contracts/openapi/<tu-servicio>.yaml`.
2. El schema que cambia en `contracts/schemas/` (ver [`docs/PROPIEDAD_ARCHIVOS.md`](docs/PROPIEDAD_ARCHIVOS.md)). El YAML solo lo referencia: cambiar el YAML sin el schema no cambia los campos.
3. Sus ejemplos en `contracts/examples/`. Un ejemplo nuevo se anota en `tools/mapa_ejemplos.json`.
4. Si cambias o quitas una ruta, `tools/trazabilidad.json`.
5. Tu ficha y una línea en `docs/CONTRACT_CHANGELOG.md`.

Dentro del YAML, el bloque `example` repite el archivo de `examples/`: actualiza ambos.

### Quién aprueba
- El dueño del archivo y los servicios que lo consumen ([matriz de dependencias](docs/DEPENDENCY_MATRIX.md)).
- Persona 8 siempre.
- Cambiar límites entre servicios, privacidad o una decisión aprobada exige además un ADR en `docs/adr/`.

Primero se fusiona el contrato; después el código.

## Reglas que no se rompen
- Ningún vínculo entre elector y voto: ni en base, API, registros ni interfaz.
- Ningún servicio accede a la base de otro.
- La IA (`ocr-service`) lee y alerta; nunca aprueba.
- No se publica una mesa sin cierre definitivo.
- Sin claves, `.env`, `.pem` ni datos reales en el repositorio.
- `snake_case` en todo JSON y un solo formato de error.
