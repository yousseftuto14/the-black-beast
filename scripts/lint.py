"""Analyse statique : syntaxe Python, syntaxe JavaScript et identité du site.

Aucun paquet supplémentaire n'est nécessaire : py_compile et node --check.
"""

from __future__ import annotations

import py_compile
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

errors: list[str] = []

sources = (
    list(ROOT.glob("*.py"))
    + list((ROOT / "src").rglob("*.py"))
    + list((ROOT / "scripts").glob("*.py"))
    + list((ROOT / "tests").glob("*.py"))
)
for path in sources:
    try:
        py_compile.compile(str(path), doraise=True)
    except Exception as error:  # noqa: BLE001 - rapport lisible
        errors.append(f"Python {path.relative_to(ROOT)} : {error}")

for path in sorted((ROOT / "mobile" / "www" / "js").glob("*.js")):
    result = subprocess.run(["node", "--check", str(path)], capture_output=True, text=True)
    if result.returncode != 0:
        errors.append(f"JavaScript {path.relative_to(ROOT)} : {result.stderr.strip()[:200]}")

html = (ROOT / "mobile" / "www" / "index.html").read_text(encoding="utf-8")
if "The Golden Beast" not in html:
    errors.append("Identité 'The Golden Beast' absente de index.html")

if errors:
    for error in errors:
        print("ERREUR " + error)
    sys.exit(1)

print(f"OK lint : {len(sources)} fichiers Python, JS et identité validés")
sys.exit(0)
