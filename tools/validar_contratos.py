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
import cifras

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

# Los ejemplos incrustados en OpenAPI cumplen el schema que declaran
for p in APIS:
    for r, ops in yaml.safe_load(p.read_text(encoding="utf-8"))["paths"].items():
        for m, op in ops.items():
            if not isinstance(op, dict): continue
            partes = [("request", op.get("requestBody") or {}), *op.get("responses", {}).items()]
            for cod, parte in partes:
                j = parte.get("content", {}).get("application/json", {})
                ref = j.get("schema", {}).get("$ref", "").split("/")[-1]
                if ref in schemas and "example" in j:
                    v = Draft202012Validator(schemas[ref], registry=reg, format_checker=FormatChecker())
                    errores += [f"{p.parent.name}: {m} {r} {cod}: ejemplo {e.json_path} {e.message}"
                                for e in v.iter_errors(j["example"])]

def canon(s):
    b = {k: v for k, v in s.items() if k not in ("hash", "generado_en")}
    b["opciones"] = sorted(b["opciones"], key=lambda o: o["opcion_id"])
    return json.dumps(b, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()

ex = lambda f: load(EJEMPLOS[f])
for f in ("snapshot-jrv001-pres.json", "snapshot-jrv002-pres.json", "snapshot-jrv001-asamb.json", "snapshot-jrv002-asamb.json"):
    s = ex(f)
    if s["hash"] != "sha256:" + hashlib.sha256(canon(s)).hexdigest(): errores.append(f"{f}: hash")

# Cifras: ejemplos y ejemplos incrustados en OpenAPI, contra la configuracion de cada papeleta
documentos = {f: ex(f) for f in EJEMPLOS}
documentos.update({f"{p.parent.name}/openapi.yaml": yaml.safe_load(p.read_text(encoding="utf-8")) for p in APIS})
configs, conflictos = cifras.configuraciones(documentos)
errores += conflictos
for f, d in documentos.items():
    errores += cifras.revisar(f, d, configs)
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
