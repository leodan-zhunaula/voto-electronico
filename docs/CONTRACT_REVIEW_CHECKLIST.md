# Checklist de PR

- [ ] Sin FK, SQL ni usuario compartido entre bases (CHK-01)
- [ ] La urna no guarda identidad, sub, IP, X-Request-Id, horas ni autoincrementos (CHK-02)
- [ ] El padrón solo está en identity (CHK-03)
- [ ] `selecciones: []` cuando no es VALIDO (CHK-04)
- [ ] `ADMIN_ELECTORAL` escrito igual en todas partes (CHK-05)
- [ ] operador ≠ revisor en API y base (CHK-06)
- [ ] Cierre definitivo responde 409 si falta evidencia (CHK-07)
- [ ] Repetir sufragio o evento no duplica (CHK-08)
- [ ] El arranque no depende del asistente (CHK-09)
- [ ] Sin `.env`, `.pem` ni datos reales (CHK-10)
- [ ] snake_case y envelope de errores únicos
- [ ] Ruta relativa, sin `/api/v1` en `paths`
- [ ] Ejemplo nuevo añadido a `tools/mapa_ejemplos.json`
- [ ] Sin firmas RSA y JWT con la misma clave
- [ ] Ningún fallo de dependencia aprueba nada
