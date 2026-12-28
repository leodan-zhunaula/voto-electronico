# auth_middleware

Autenticación y permisos según `AUTH_CONTRACT.md` (todavía `IN_REVIEW`). Lo mantiene Persona 8.

## Uso

```python
from auth_middleware import Verificador, proteger, publico, requiere, exigir_ambito

app = crear_app("acta-service")            # http_conventions
proteger(app, Verificador.desde_entorno())  # JWT_KID, JWT_PUBLIC_KEY_FILE

@api.get("/actas/<id>")
@requiere(["PRESIDENTE_JRV", "REVISOR"], ["ocr-service"])  # x-roles, x-servicios
def ver(id):
    acta = buscar(id)
    exigir_ambito(proceso_id=acta.proceso_id, recinto_id=acta.recinto_id, jrv_id=acta.jrv_id)
    ...

@api.post("/cabina/firmas")
@publico
def firmar(): ...
```

- Toda ruta `/api/v1` lleva `@requiere` o `@publico`; si no, responde 500 y lo registra.
- Orden: `@api.route`, `@requiere`, `@idempotente`, función.
- En la vista: `g.actor`, `g.rol` (`None` en tokens de servicio), `g.ambito`, `g.claims`.
- `proceso_en="id"` cuando `{id}` es el proceso.
- `recinto_de_mesa(proceso_id, jrv_id)` cuando el coordinador entra a una ruta de mesa.

## Para llamar a otro servicio

```python
identidad = Cliente(url, token=TokenServicio.desde_entorno("acta-service"))  # IDENTITY_URL, SERVICE_SECRET
```

## Lo que comprueba solo

| Fallo | Respuesta |
|---|---|
| Sin token, firma, `alg`, `kid`, tiempos o claims inválidos | 401 |
| Rol o servicio no admitido | 403 |
| `proceso_id`, `recinto_id` o `jrv_id` de la URL, consulta o cuerpo fuera del ámbito | 403 |
| Ruta de mesa sin `proceso_id` | 400 |

## Lo que le toca a cada servicio

- **Listados:** filtrar por `g.ambito`. Si no llega `jrv_id`, el paquete no filtra nada.
- **Recursos por `{id}`:** llamar a `exigir_ambito` con los datos de la base.
- Identificadores anidados dentro del cuerpo: no se revisan.
- Reglas de negocio (p. ej. que el REVISOR no sea operador).
