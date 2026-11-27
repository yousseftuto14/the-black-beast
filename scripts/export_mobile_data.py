"""Exporte les données Python vers l'application mobile (fichier JS autonome).

Relancer ce script après chaque modification du catalogue, de la base de
règles ou des données de démonstration pour resynchroniser l'APK.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.api import sample_data
from src.builder.knowledge_base import KB
from src.models.french_names import FRENCH_NAMES

OUT = ROOT / "mobile" / "www" / "js" / "data.js"
FRENCH_OUT = ROOT / "mobile" / "www" / "js" / "french.js"
VERSION_FILE = ROOT / "mobile" / "www" / "version.json"

# Le manifeste de version est la source de vérité : aucune copie en dur ici.
try:
    VERSION = str(json.loads(VERSION_FILE.read_text(encoding="utf-8")).get("version", "0.0.0"))
except (OSError, ValueError):
    VERSION = "0.0.0"

table = []
for key, meta in KB._cards.items():
    table.append(
        {
            "k": key,
            "e": meta.elixir,
            "r": sorted(meta.roles),
            "a": sorted(meta.archetypes),
            "s": list(meta.synergies),
            "w": list(meta.weak_to),
        }
    )

payload = {
    "version": VERSION,
    "catalog": sample_data.catalog(),
    "player": sample_data.player(),
    "battles": sample_data.battlelog(),
    "rules": table,
}

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(
    "/* Généré automatiquement par scripts/export_mobile_data.py - ne pas éditer à la main. */\n"
    "window.CR_DATA = " + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + ";\n",
    encoding="utf-8",
)
FRENCH_OUT.write_text(
    "/* Noms français officiels - généré par scripts/export_mobile_data.py. */\n"
    "window.CR_FR = " + json.dumps(FRENCH_NAMES, ensure_ascii=False, separators=(",", ":")) + ";\n",
    encoding="utf-8",
)
print(f"OK {OUT.relative_to(ROOT)} ({OUT.stat().st_size} octets, {len(table)} règles)")
print(f"OK {FRENCH_OUT.relative_to(ROOT)} ({len(FRENCH_NAMES)} noms français)")
