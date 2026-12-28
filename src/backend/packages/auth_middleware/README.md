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
| Ruta de mesa sin `proceso_id` (usuario con ámbito de proceso) | 400 |
| Cuerpo JSON demasiado anidado (usuario con ámbito) | 400 |

En `GET` el `proceso_id` debe ir en la URL. Para `ADMIN_ELECTORAL`, auditor sin ámbito y servicios, el paquete no lo exige: lo valida tu servicio.

## Lo que le toca a cada servicio

- **Listados:** filtrar por `g.ambito`. Si no llega `jrv_id`, el paquete no filtra nada.
- **Coordinador fuera de rutas `{jrv_id}`:** un `jrv_id` en la consulta o el cuerpo no se compara con su recinto.
- **Recursos por `{id}`:** llamar a `exigir_ambito(proceso_id=…, recinto_id=…, jrv_id=…)` con los datos de tu base. Un `None` en una clave que el usuario tiene en su ámbito responde 403; omite la clave solo si el recurso no la tiene por diseño.
- **Identificadores anidados en el cuerpo:** no se revisan. No los uses sin `exigir_ambito`.
- **Coordinador en ruta de mesa:** sin `recinto_de_mesa`, la ruta responde 500 para todos.
- Los UUID se comparan como texto: envíalos en minúsculas.
- Reglas de negocio (p. ej. que el REVISOR no sea operador).

## Token de servicio

- Se reutiliza hasta 60 s antes de vencer; solo un hilo lo renueva.
- Si `identity` falla, se usa el vigente y no se reintenta durante los 5 s siguientes al fallo; sin token vigente, 503.
- `identity-jrv-service` no necesita pedírselo a sí mismo por HTTP: queda por decidir (M-20).

## Comprobar tus rutas

```bash
pip install -r tools/requirements-dev.txt
pytest tests/unit/test_auth_middleware.py tests/unit/test_escalada_privilegios.py
```

`test_escalada_privilegios.py` arma en memoria las rutas de todos los `openapi.yaml` y prueba cada rol, cada servicio y tokens falsos. Si cambias `x-roles` o `x-servicios`, córrela. No prueba tus reglas sobre datos: eso va en las pruebas de tu servicio.
