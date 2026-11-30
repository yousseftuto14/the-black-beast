"""Contrôle qualité global — The Golden Beast.

Lance successivement les contrôles disponibles et vérifie quelques invariants
statiques (identité, noms français, doublons de règles, compte à rebours).
Non destructif, sans installation de paquet, sans accès aux secrets.
"""
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

checks = []
for script in ("icon_check.py", "boot_check.py"):
    p = subprocess.run([sys.executable, str(ROOT / "scripts" / script)],
                       capture_output=True, text=True, timeout=600)
    ok = p.returncode == 0 and "RESULTAT: SAIN" in p.stdout
    checks.append({"name": script, "ok": ok, "detail": p.stdout.splitlines()[-1] if p.stdout else p.stderr[:150]})

doc = (ROOT / "DOCUMENTATION_TOTALE.md").read_text(encoding="utf-8")
rules_section = doc.split("## SOMMAIRE", 1)[0]
rules = re.findall(r"(?m)^(\d+)\. \*\*", rules_section)
dup = sorted({n for n in rules if rules.count(n) > 1}, key=int)
checks.append({"name": "Règles MD uniques", "ok": not dup, "detail": f"{len(rules)} règles, doublons: {dup}"})

js = (ROOT / "mobile" / "www" / "js" / "app.js").read_text(encoding="utf-8")
html = (ROOT / "mobile" / "www" / "index.html").read_text(encoding="utf-8")
checks.append({
    "name": "Identité affichée",
    "ok": "The Golden Beast" in html and "Youssef The Golden Beast" not in html,
    "detail": "nom principal dans index.html",
})
checks.append({
    "name": "Compte à rebours robuste",
    "ok": "Date.now()" in js and "clearAppBadge" in js and "setAppBadge" in js,
    "detail": "progression réelle + badge + watchdogs",
})
checks.append({
    "name": "Mise à jour en arrière-plan",
    "ok": ("reg.update()" in js or "registration.update()" in js) and any(
        "DOWNLOAD_SERVICE" in p.read_text(encoding="utf-8")
        for p in (
            ROOT / "mobile" / "android" / "app" / "src" / "main" / "java" / "com" / "youssef" / "clashintel" / "MainActivity.java",
            ROOT / "mobile" / "android" / "app" / "src" / "main" / "java" / "com" / "youssef" / "clashintel" / "UpdateController.java",
        )
    ),
    "detail": "service worker + DownloadManager",
})

report = {"at": time.strftime("%Y-%m-%d %H:%M:%S"), "ok": all(c["ok"] for c in checks), "checks": checks}
DATA.mkdir(exist_ok=True)
(DATA / "quality_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
for c in checks:
    print(("OK   " if c["ok"] else "WARN ") + c["name"] + " — " + c["detail"])
print("RESULTAT:", "SAIN" if report["ok"] else "A VERIFIER")
