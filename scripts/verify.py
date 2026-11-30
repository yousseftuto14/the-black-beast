"""Vérifications complémentaires : santé du projet et contrôle qualité global.

Enchaîne :
  1. scripts/boot_check.py   — syntaxe, tests, cohérence version locale / sources de vérité,
                              propreté de deploy_ready, sauvegarde ;
  2. scripts/quality_check.py — invariants d'identité, de règles et d'interface.

Les deux scripts écrivent leur rapport daté dans data/. Ce script ne publie
rien en ligne et ne modifie ni secrets ni configuration.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(script: str) -> bool:
    result = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / script)],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    output = (result.stdout + result.stderr).strip()
    if output:
        print(output)
    ok = result.returncode == 0 and "RESULTAT: SAIN" in output
    print(("OK   " if ok else "WARN ") + script)
    return ok


def main() -> int:
    results = [run("boot_check.py"), run("quality_check.py")]
    ok = all(results)
    print("RESULTAT:", "SAIN" if ok else "A VERIFIER")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
