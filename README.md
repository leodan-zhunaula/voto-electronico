# Voto electrónico DAWA

Simulación académica de voto electrónico para Ecuador. **No es un sistema oficial y solo usa datos ficticios.**

**Estado:** base de contratos en borrador, para revisión del equipo. Todavía no hay código de los servicios, `docker-compose.yml` ni `src/backend/db/init.sql`.

## Estructura
```
docs/     Equipo: guía maestra, carpeta y zip de cada integrante, revisión
specs/    Fuente de verdad (SDD): contexto, requisitos, contratos, arquitectura
odd/      Seguimiento de implementación y refactor (ODD)
src/      Código: backend/ (services, packages, db, seeds) y frontend/
tools/    Validador de contratos y empaquetador
AGENTS.md Reglas para agentes de IA
```

## Cómo trabajamos
**SDD** para las primeras fases y para todo cambio de comportamiento, contrato o documentación. **ODD** para implementar y refactorizar, con la ceremonia que pida el tamaño y el riesgo del cambio.

## Equipo
| Persona | Servicio | Ficha |
|---|---|---|
| 1 | electoral-service | [ficha](specs/servicios/electoral-service.md) |
| 2 | identity-jrv-service | [ficha](specs/servicios/identity-jrv-service.md) |
| 3 | ballot-service | [ficha](specs/servicios/ballot-service.md) |
| 4 | acta-service | [ficha](specs/servicios/acta-service.md) |
| 5 | ocr-service | [ficha](specs/servicios/ocr-service.md) |
| 6 | reconciliation-service | [ficha](specs/servicios/reconciliation-service.md) |
| 7 | results-service | [ficha](specs/servicios/results-service.md) |
| 5 | assistant-service | [ficha](specs/servicios/assistant-service.md) |
| 8 | Coordinación e integración | [ficha](specs/servicios/coordinacion.md) |

## Para empezar
1. Lee [`specs/CONTEXTO.md`](specs/CONTEXTO.md), tu carpeta en [`docs/equipo/`](docs/equipo/README.md), [`docs/INSTRUCCIONES_EQUIPO.md`](docs/INSTRUCCIONES_EQUIPO.md), [`specs/sistema/RESPONSABILIDADES.md`](specs/sistema/RESPONSABILIDADES.md) y tu ficha.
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
1. `specs/contracts/openapi/<tu-servicio>.yaml`.
2. El schema que cambia en `specs/contracts/schemas/` (ver [`docs/PROPIEDAD_ARCHIVOS.md`](docs/PROPIEDAD_ARCHIVOS.md)). El YAML solo lo referencia: cambiar el YAML sin el schema no cambia los campos.
3. Sus ejemplos en `specs/contracts/examples/`. Un ejemplo nuevo se anota en `tools/mapa_ejemplos.json`.
4. Si cambias o quitas una ruta, `tools/trazabilidad.json`.
5. Tu ficha y una línea en `docs/CONTRACT_CHANGELOG.md`.

Dentro del YAML, el bloque `example` repite el archivo de `examples/`: actualiza ambos.

### Quién aprueba
- El dueño del archivo y los servicios que lo consumen ([matriz de dependencias](specs/sistema/DEPENDENCY_MATRIX.md)).
- Persona 8 siempre.
- Cambiar límites entre servicios, privacidad o una decisión aprobada exige además un ADR en `specs/sistema/adr/`.

Primero se fusiona el contrato; después el código.

## Reglas que no se rompen
- Ningún vínculo entre elector y voto: ni en base, API, registros ni interfaz.
- Ningún servicio accede a la base de otro.
- La IA (`ocr-service`) lee y alerta; nunca aprueba.
- No se publica una mesa sin cierre definitivo.
- Sin claves, `.env`, `.pem` ni datos reales en el repositorio.
- `snake_case` en todo JSON y un solo formato de error.
