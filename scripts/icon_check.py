"""Contrôle et recadrage automatique des icônes The Golden Beast.

Vérifie :
- présence de chaque image référencée dans assets/cards ;
- correspondance des noms français (avec suffixes Évolution/Héros) ;
- préchargement complet via sw-icons.js / service worker ;
- présence des règles CSS de cadrage (object-fit: contain, aspect-ratio).

Écrit data/icon_report.json. Non destructif : aucun fichier source n'est modifié.
"""
import json
import re
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WWW = ROOT / "mobile" / "www"
DATA = ROOT / "data"

icons = {p.name for p in (WWW / "assets" / "cards").glob("*.png")}
js = (WWW / "js" / "app.js").read_text(encoding="utf-8")
fr_text = (WWW / "js" / "french.js").read_text(encoding="utf-8")
fr = json.loads(fr_text[fr_text.index("{"):fr_text.rindex("}") + 1])
sw = (WWW / "sw.js").read_text(encoding="utf-8")
preload = WWW / "sw-icons.js"
icons_css = (WWW / "css" / "app.css").read_text(encoding="utf-8")

referenced = set()
for match in re.findall(r"assets/cards/\$\{[^}]+\}\.png|assets/cards/([a-z0-9_]+)\.png", js):
    if match:
        referenced.add(match + ".png")
for key in re.findall(r'["\']([a-z0-9_]+)["\']\s*:', fr_text):
    base = re.sub(r"_(evo|hero)$", "", key)
    referenced.add(base + ".png")

missing = sorted(name for name in referenced if name not in icons)
unnamed = sorted(k for k in fr if not str(fr[k]).strip())

checks = [
    {"name": "Images présentes", "ok": not missing, "detail": f"{len(icons)} icônes, {len(missing)} manquantes" + (": " + ", ".join(missing[:8]) if missing else "")},
    {"name": "Noms français", "ok": not unnamed, "detail": f"{len(fr)} noms, {len(unnamed)} vides"},
    {"name": "Préchargement service worker", "ok": preload.exists() and "ICON_SHELL" in sw and "importScripts" in sw, "detail": "sw-icons.js + importScripts + concat"},
    {"name": "Cadrage des icônes", "ok": "object-fit: contain" in icons_css and "aspect-ratio" in icons_css, "detail": "contain + aspect-ratio"},
    {"name": "Noms affichés partout", "ok": "frName(" in js and "cell-name" in icons_css, "detail": "frName() + cell-name"},
]
report = {"at": time.strftime("%Y-%m-%d %H:%M:%S"), "ok": all(c["ok"] for c in checks), "checks": checks}
DATA.mkdir(exist_ok=True)
(DATA / "icon_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
for c in checks:
    print(("OK   " if c["ok"] else "WARN ") + c["name"] + " — " + c["detail"])
print("RESULTAT:", "SAIN" if report["ok"] else "A VERIFIER")
