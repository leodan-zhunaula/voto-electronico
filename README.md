# Voto electrónico DAWA

Simulación académica de voto electrónico para Ecuador. **No es un sistema oficial y solo usa datos ficticios.**

**Estado:** base de contratos en borrador, para revisión del equipo. Todavía no hay código de los servicios, `docker-compose.yml` ni `src/backend/db/init.sql`.

## Estructura
```
docs/     Equipo: guía maestra, índice de carpetas, revisión
specs/    Especificación (SDD flexible)
  servicios/<servicio>/   Carpeta de cada integrante: README, ficha, API, schemas, ejemplos
  contracts/              Lo común: convenciones, errores, autenticación
  sistema/                Responsabilidades, estados, dependencias, decisiones
odd/      Seguimiento de implementación y refactor (ODD)
src/      Código: backend/ (services, packages, db, seeds) y frontend/
tools/    Validador de contratos
AGENTS.md Reglas para agentes de IA
```

## Cómo trabajamos
**SDD flexible** para definir y cambiar comportamiento: la exigencia depende del impacto. **ODD** para implementar y refactorizar.

Tu carpeta está en [`docs/EQUIPO.md`](docs/EQUIPO.md).

## Para empezar
1. Lee [`specs/CONTEXTO.md`](specs/CONTEXTO.md), el `README.md` de tu carpeta y [`specs/sistema/RESPONSABILIDADES.md`](specs/sistema/RESPONSABILIDADES.md).
2. Instala el validador (Python 3.11 o superior):
```bash
git clone https://github.com/leodan-zhunaula/voto-electronico.git
cd voto-electronico
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r tools/requirements.txt
python tools/validar_contratos.py
```

## Proponer un cambio (siempre por PR)
Nadie sube directo a `main`.

```bash
git switch main && git pull
git switch -c contract/ballot-nuevo-campo     # contract/<servicio>-<tema> o feat/<servicio>-<tema>
# editar, validar
python tools/validar_contratos.py
git add -A && git commit -m "contract(ballot): explicar el cambio"
git push -u origin HEAD                        # y abrir el Pull Request
```

### Si cambias tu API
En tu carpeta `specs/servicios/<tu-servicio>/`, en el mismo PR:
1. `openapi.yaml`.
2. El schema en `schemas/`. El YAML solo lo referencia: cambiar el YAML sin el schema no cambia los campos.
3. Sus ejemplos en `examples/`. Un ejemplo nuevo se anota en `tools/mapa_ejemplos.json`. El bloque `example` del YAML repite ese archivo.
4. `ficha.md` y una línea en `docs/CONTRACT_CHANGELOG.md`. Si cambias o quitas una ruta, también `tools/trazabilidad.json`.

## Cuánta revisión pide cada cambio
La exigencia depende del impacto del cambio.

| Cambio | Cómo | Revisa |
|---|---|---|
| Menor y compatible (redacción, ejemplos, campo opcional, detalle interno) | Especificación y código en el mismo PR | El dueño |
| Afecta a otro servicio (ruta, campo obligatorio, estado, error, evento) | PR de especificación primero; luego el código | Consumidores y Persona 8 |
| Cambia límites, privacidad o una decisión aprobada | PR de especificación y ADR | Persona 8 |

- Una especificación puede empezar corta y completarse mientras se aprende.
- Se puede prototipar contra una especificación `DRAFT` o `IN_REVIEW`, sabiendo que puede cambiar.
- Lo que no vale: que código fusionado y `specs/` digan cosas distintas.
- Todo cambio de contrato se anota en `docs/CONTRACT_CHANGELOG.md` y pasa `python tools/validar_contratos.py`.

Los schemas que usan varios servicios están en [`docs/PROPIEDAD_ARCHIVOS.md`](docs/PROPIEDAD_ARCHIVOS.md).

## Reglas que no se rompen
- Ningún vínculo entre elector y voto: ni en base, API, registros ni interfaz.
- Ningún servicio accede a la base de otro.
- La IA (`ocr-service`) lee y alerta; nunca aprueba.
- No se publica una mesa sin cierre definitivo.
- Sin claves, `.env`, `.pem` ni datos reales en el repositorio.
- `snake_case` en todo JSON y un solo formato de error.
