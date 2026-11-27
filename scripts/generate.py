"""Régénère tous les artefacts dérivés du projet The Golden Beast.

Sources de vérité :
  - schéma et migrations de la base  : src/online/online_app.py :: _db()
  - données du catalogue et démos    : src/builder/knowledge_base.py, src/api/sample_data.py
  - noms français                    : src/models/french_names.py

Artefacts régénérés :
  - data/community.db (schéma/migrations)
  - mobile/www/js/data.js et french.js (données de l'application mobile)
  - sorties/* (rapports générés)
  - data/generated_types.json (types dérivés des données générées)
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def run(script: str) -> None:
    result = subprocess.run([sys.executable, str(ROOT / script)], cwd=ROOT)
    if result.returncode != 0:
        raise SystemExit(f"Échec de la génération : {script} (code {result.returncode})")


def infer(value: object) -> object:
    """Décrit la forme d'une valeur (utilisé pour le fichier de types généré)."""
    if isinstance(value, dict):
        return {key: infer(item) for key, item in value.items()}
    if isinstance(value, list):
        return [infer(value[0])] if value else []
    return type(value).__name__


def payload_from(js_path: Path, variable: str) -> object:
    text = js_path.read_text(encoding="utf-8")
    marker = f"window.{variable} = "
    if marker not in text:
        raise SystemExit(f"Variable {variable} introuvable dans {js_path.name}")
    return json.loads(text.split(marker, 1)[1].rsplit(";", 1)[0])


def main() -> int:
    # 1. Base de données : schéma et migrations (source : online_app._db).
    from src.online.online_app import _db

    conn = _db()
    tables = [
        row[0]
        for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    ]
    conn.close()
    print(f"OK base de données : {len(tables)} tables")

    # 2. Données et pages générées.
    run("scripts/export_mobile_data.py")
    run("generer_rapports.py")

    # 3. Types dérivés des données générées.
    data = payload_from(ROOT / "mobile" / "www" / "js" / "data.js", "CR_DATA")
    french = payload_from(ROOT / "mobile" / "www" / "js" / "french.js", "CR_FR")
    types = {
        "CR_DATA": infer(data),
        "CR_FR": {key: infer(value) for key, value in list(french.items())[:1]},
    }
    out = ROOT / "data" / "generated_types.json"
    out.write_text(json.dumps(types, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"OK types générés : {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
