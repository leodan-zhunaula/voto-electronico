"""Regenera el zip de revision de cada integrante desde specs/. Uso: python tools/empaquetar.py"""
import json, pathlib, re, zipfile

R = pathlib.Path(__file__).resolve().parent.parent
C = R / "specs" / "contracts"
EQUIPO = {
    "persona-1-electoral": ["electoral-service"],
    "persona-2-identity-jrv": ["identity-jrv-service"],
    "persona-3-ballot": ["ballot-service"],
    "persona-4-acta": ["acta-service"],
    "persona-5-ocr": ["ocr-service", "assistant-service"],
    "persona-6-reconciliation": ["reconciliation-service"],
    "persona-7-results": ["results-service"],
    "persona-8-coordinacion": [],
}
REF = re.compile(r"([\w-]+\.schema\.json)")


def archivos(carpeta, servicios):
    base = [R / "AGENTS.md", R / "specs/CONTEXTO.md", R / "specs/REQUISITOS.md", R / "odd/README.md",
            R / "odd/tasks/_plantilla.md", R / "docs/equipo" / carpeta / "README.md"]
    if not servicios:  # Persona 8 revisa todo
        return base + [p for d in ("specs", "tools") for p in (R / d).rglob("*")
                       if p.is_file() and "__pycache__" not in p.parts]
    base += list(C.glob("*.md")) + list((R / "specs/sistema").rglob("*.md"))
    pendientes = set()
    for s in servicios:
        api = C / "openapi" / f"{s}.yaml"
        base += [api, R / "specs/servicios" / f"{s}.md"]
        pendientes |= set(REF.findall(api.read_text(encoding="utf-8")))
    esquemas = set()
    while pendientes:
        n = pendientes.pop()
        esquemas.add(n)
        pendientes |= set(REF.findall((C / "schemas" / n).read_text(encoding="utf-8"))) - esquemas
    mapa = json.loads((R / "tools/mapa_ejemplos.json").read_text(encoding="utf-8"))
    base += [C / "schemas" / n for n in esquemas]
    base += [C / "examples" / f for f, s in mapa.items() if f"{s}.schema.json" in esquemas]
    return base


for carpeta, servicios in EQUIPO.items():
    destino = R / "docs/equipo" / carpeta / f"{carpeta}.zip"
    lista = sorted(set(archivos(carpeta, servicios)))
    with zipfile.ZipFile(destino, "w") as z:
        for p in lista:  # fecha fija: mismo contenido, mismo zip
            info = zipfile.ZipInfo(p.relative_to(R).as_posix(), (2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, p.read_bytes())
    print(carpeta, len(lista), "archivos")
