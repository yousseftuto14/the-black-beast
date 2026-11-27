"""Assemblage de la version : artefacts générés + compilation des sources Python.

Ce script ne publie rien en ligne : il prépare et valide localement la version.
"""

from __future__ import annotations

import json
import py_compile
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def main() -> int:
    generated = [
        ROOT / "data" / "community.db",
        ROOT / "data" / "generated_types.json",
        ROOT / "mobile" / "www" / "js" / "data.js",
        ROOT / "mobile" / "www" / "js" / "french.js",
    ]
    missing = [str(path.relative_to(ROOT)) for path in generated if not path.exists()]
    if missing:
        print("Artefacts manquants (lancer 'npm run generate') : " + ", ".join(missing))
        return 1

    sources = (
        list(ROOT.glob("*.py"))
        + list((ROOT / "src").rglob("*.py"))
        + list((ROOT / "scripts").glob("*.py"))
    )
    for path in sources:
        py_compile.compile(str(path), doraise=True)

    manifest = json.loads((ROOT / "mobile" / "www" / "version.json").read_text(encoding="utf-8"))
    print(
        f"OK build : {len(sources)} sources Python compilées, "
        f"version {manifest.get('version')} build {manifest.get('build')}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
