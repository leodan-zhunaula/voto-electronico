# Voto electrónico DAWA

Simulación académica de voto electrónico para Ecuador. **No es un sistema oficial y solo usa datos ficticios.**

**Estado:** base de contratos en borrador, para revisión del equipo. Todavía no hay código de los servicios, `docker-compose.yml` ni `src/backend/db/init.sql`.

## Estructura
```
docs/     Equipo: guía maestra, índice de carpetas, revisión
specs/    Especificación: contratos y arquitectura
  servicios/<servicio>/   Carpeta de cada integrante: README, ficha, API, schemas, ejemplos
  contracts/              Lo común: convenciones, errores, autenticación
  sistema/                Responsabilidades, estados, dependencias, decisiones
odd/      Seguimiento de implementación y refactor (ODD)
src/      Código: backend/ (services, packages, db, seeds) y frontend/
tools/    Validador de contratos
AGENTS.md Reglas para agentes de IA
```

## Cómo trabajamos
| Fase | Cuándo | Cómo se trabaja |
|---|---|---|
| 1. **SDD flexible** | Primeras implementaciones y cambios sobre el borrador base | Se parte de `specs/`, se ajusta lo necesario y se implementa. Sin ceremonia estricta: especificación y código pueden ir en el mismo PR |
| 2. **ODD** | El desarrollo posterior, ya con la base asentada | La ceremonia crece con el tamaño y el riesgo del cambio |

La fase 1 termina cuando la primera versión de cada servicio cumple su contrato y sus consumidores pueden usarlo. Persona 8 lo anuncia.

En las dos fases:
- `specs/` debe decir lo mismo que el código fusionado.
- Si un cambio afecta a otro servicio, avísale a su dueño en el PR.
- Cambiar límites entre servicios, privacidad o una decisión aprobada requiere un ADR en `specs/sistema/adr/` y a Persona 8.
- Los cambios de contrato se anotan en `docs/CONTRACT_CHANGELOG.md` y `python tools/validar_contratos.py` debe pasar.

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

Revisa el dueño de la carpeta; si afecta a otro servicio, también su dueño y Persona 8.

Los schemas que usan varios servicios están en [`docs/PROPIEDAD_ARCHIVOS.md`](docs/PROPIEDAD_ARCHIVOS.md).

## Reglas que no se rompen
- Ningún vínculo entre elector y voto: ni en base, API, registros ni interfaz.
- Ningún servicio accede a la base de otro.
- La IA (`ocr-service`) lee y alerta; nunca aprueba.
- No se publica una mesa sin cierre definitivo.
- Sin claves, `.env`, `.pem` ni datos reales en el repositorio.
- `snake_case` en todo JSON y un solo formato de error.
