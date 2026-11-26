"""Génère la liste de préchargement de toutes les icônes de cartes.

Écrit mobile/www/sw-icons.js et met à jour mobile/www/sw.js pour inclure
l'ensemble des images dans le cache du service worker : aucune icône n'est
téléchargée à l'écran, tout est disponible immédiatement après l'installation.
"""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WWW = ROOT / "mobile" / "www"
CARDS = WWW / "assets" / "cards"
OUT = WWW / "sw-icons.js"
SW = WWW / "sw.js"

icons = sorted(p.name for p in CARDS.glob("*.png"))
paths = ["/mobile/assets/cards/" + name for name in icons]
OUT.write_text(
    "/* Généré par scripts/generate_icon_preload.py — ne pas modifier à la main. */\n"
    "const ICON_SHELL = " + json.dumps(paths, ensure_ascii=False) + ";\n",
    encoding="utf-8",
)

text = SW.read_text(encoding="utf-8")
if "importScripts('./sw-icons.js');" not in text:
    text = text.replace(
        "const CACHE =",
        "importScripts('./sw-icons.js');\nconst CACHE =",
        1,
    )
text = re.sub(r"\n\];\n\nself\.addEventListener\('install'",
              "\n].concat(ICON_SHELL);\n\nself.addEventListener('install'", text, count=1)
if "].concat(ICON_SHELL)" not in text:
    text = text.replace("];\n\nself.addEventListener('install'", "].concat(ICON_SHELL);\n\nself.addEventListener('install'", 1)
SW.write_text(text, encoding="utf-8")
print("icônes préchargées:", len(paths))
