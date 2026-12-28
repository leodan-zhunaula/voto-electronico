# src: implementación

| Ruta | Contenido |
|---|---|
| `backend/services/` | Un microservicio Flask por carpeta |
| `backend/packages/` | Código común sin lógica de negocio |
| `backend/db/`, `backend/seeds/` | SQL y datos ficticios |
| `frontend/` | Next.js |

Se programa contra `specs/`: primero SDD flexible y después ODD ([`AGENTS.md`](../AGENTS.md#dos-fases)). `docker-compose.yml` irá en la raíz, como pide el enunciado.
