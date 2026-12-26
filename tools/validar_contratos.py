#!/usr/bin/env python3
"""Valida schemas, ejemplos, OpenAPI e invariantes. Uso: python tools/validar_contratos.py
Requiere: jsonschema, referencing, pyyaml, openapi-spec-validator, cryptography."""
import base64, hashlib, json, pathlib, sys
import yaml
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from jsonschema import Draft202012Validator, FormatChecker
from openapi_spec_validator import validate
from referencing import Registry, Resource

S = pathlib.Path(__file__).resolve().parent.parent / "specs"
C = S / "contracts"
# schemas, examples y openapi: los comunes en contracts/, el resto en la carpeta de su servicio
SCHEMAS = {p.name: p for p in S.rglob("*.schema.json")}
EJEMPLOS = {p.name: p for p in S.rglob("*.json") if p.parent.name == "examples"}
APIS = sorted(S.glob("servicios/*/openapi.yaml"))
load = lambda p: json.loads(p.read_text(encoding="utf-8"))
schemas = {n: load(p) for n, p in SCHEMAS.items()}
reg = Registry().with_resources((s["$id"], Resource.from_contents(s)) for s in schemas.values())
errores = []
for s in schemas.values():
    Draft202012Validator.check_schema(s)

# Que ejemplo valida contra que schema
MAPA = load(pathlib.Path(__file__).with_name("mapa_ejemplos.json"))
ejemplos = set(EJEMPLOS) - {"mocks.json"}
if ejemplos != set(MAPA):
    errores.append(f"mapa_ejemplos.json desactualizado: {ejemplos ^ set(MAPA)}")
for f, s in MAPA.items():
    v = Draft202012Validator(schemas[f"{s}.schema.json"], registry=reg, format_checker=FormatChecker())
    for e in v.iter_errors(load(EJEMPLOS[f])):
        errores.append(f"{f}: {e.json_path} {e.message}")

ids = []
for p in APIS:
    spec = yaml.safe_load(p.read_text(encoding="utf-8"))
    try:
        validate(spec, base_uri=p.as_uri())
    except Exception as e:
        errores.append(f"{p.parent.name}: {str(e)[:300]}")
    for r, ops in spec["paths"].items():
        for m, op in ops.items():
            if m == "servers": continue
            if "TODO" in json.dumps(op): errores.append(f"{p.parent.name}: TODO en {m} {r}")
            for cod, resp in op["responses"].items():
                if cod in ("200", "201", "202") and r != "/health" and "content" not in resp:
                    errores.append(f"{p.parent.name}: {m} {r} {cod} sin esquema")
    errores += [f"{p.parent.name}: prefijo duplicado en {r}" for r in spec["paths"] if r.startswith("/api")]

def canon(s):
    b = {k: v for k, v in s.items() if k not in ("hash", "generado_en")}
    b["opciones"] = sorted(b["opciones"], key=lambda o: o["opcion_id"])
    return json.dumps(b, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()

ex = lambda f: load(EJEMPLOS[f])
for f in ("snapshot-jrv001-pres.json", "snapshot-jrv002-pres.json", "snapshot-jrv001-asamb.json", "snapshot-jrv002-asamb.json"):
    s = ex(f)
    if s["hash"] != "sha256:" + hashlib.sha256(canon(s)).hexdigest(): errores.append(f"{f}: hash")
    if s["total"] != s["validos"] + s["blancos"] + s["nulos"]: errores.append(f"{f}: total")
    if s["marcas_validas"] != sum(o["votos"] for o in s["opciones"]): errores.append(f"{f}: marcas")

# Cifras posibles: cada papeleta marca una opcion como maximo una vez y respeta el limite de marcas
maximos = {p["papeleta_id"]: p["max_selecciones"] for p in ex("papeletas-jrv001.json")["papeletas"]}
def cifras_posibles(f, d):
    if isinstance(d, list):
        for x in d: cifras_posibles(f, x)
    elif isinstance(d, dict):
        if "validos" in d and "opciones" in d:
            v, m = d["validos"], d["marcas_validas"]
            if any(o["votos"] > v for o in d["opciones"]): errores.append(f"{f}: una opcion supera los validos")
            if not v <= m <= v * maximos.get(d.get("papeleta_id"), len(d["opciones"])):
                errores.append(f"{f}: marcas fuera de los limites")
        for x in d.values(): cifras_posibles(f, x)
for f in EJEMPLOS: cifras_posibles(f, ex(f))
for ev, sn in (("evento-jrv001.json", "snapshot-jrv001-pres.json"), ("evento-jrv002.json", "snapshot-jrv002-pres.json")):
    for p, s in zip(ex(ev)["papeletas"], (ex(sn), ex(sn.replace("pres", "asamb")))):
      if any(p[k] != s[k] for k in ("opciones", "validos", "blancos", "nulos", "total")) or p["snapshot_hash"] != s["hash"]:
        errores.append(f"{ev}: no coincide con su snapshot")
r = ex("resultados-consolidados.json")
if [o["votos"] for o in r["opciones"]] != [75, 45] or (r["total"], r["opciones"][0]["porcentaje"]) != (140, 62.5):
    errores.append("consolidado no coincide con el escenario semilla")
cred = ex("sufragio-request.json")["credencial"]
pub = serialization.load_pem_public_key(ex("clave-publica-jrv001.json")["clave_publica_pem"].encode())
try:
    pub.verify(base64.b64decode(cred["firma"]), base64.b64decode(cred["token"]),
               padding.PSS(padding.MGF1(hashes.SHA384()), 48), hashes.SHA384())
except Exception:
    errores.append("sufragio-request.json: firma no verifica con la clave publica de ejemplo")
tz = load(pathlib.Path(__file__).with_name("trazabilidad.json"))
esperados = [f"RF-{i:02d}" for i in range(1, 75)] + [f"RNF-{i:02d}" for i in range(1, 11)] + [f"CA-{i:02d}" for i in range(1, 17)]
errores += [f"trazabilidad: falta {i}" for i in esperados if i not in tz]
specs = {p.parent.name: yaml.safe_load(p.read_text(encoding="utf-8")) for p in APIS}
for k, t in tz.items():
    if k.startswith("RF-") and not t["rutas"]: errores.append(f"trazabilidad: {k} sin ruta")
    for svc, ruta in t["rutas"]:
        m, path = ruta.split(" ", 1)
        if m.lower() not in specs[svc]["paths"].get(path, {}): errores.append(f"trazabilidad: {k} apunta a {svc} {ruta}, que no existe")
print("\n".join(errores) if errores else f"OK: {len(schemas)} schemas, {len(MAPA)} ejemplos, {len(APIS)} OpenAPI, invariantes, 74 RF / 10 RNF / 16 CA trazados")
sys.exit(1 if errores else 0)
