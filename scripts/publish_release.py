"""Outil interne : publier une nouvelle version sur tous les fichiers d'un coup.

Usage :
    python scripts/publish_release.py 1.3.8 "Première note" "Deuxième note"

L'assistant l'appelle après chaque modification. Aucune action n'est demandée
à l'utilisateur : les APK installés détectent la version via /api/version et
rechargent l'interface automatiquement.
"""
import json
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION_FILE = ROOT / "mobile" / "www" / "version.json"
GRADLE = ROOT / "mobile" / "android" / "app" / "build.gradle"


def replace(path: Path, old: str, new: str) -> None:
    if not path.exists():
        return
    text = path.read_text(encoding="utf-8")
    if old in text:
        path.write_text(text.replace(old, new), encoding="utf-8")


def main() -> int:
    if len(sys.argv) < 3:
        print("Usage: python scripts/publish_release.py <version> <note1> [note2 ...]")
        return 2
    version = sys.argv[1].strip()
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        print("Version invalide (attendu x.y.z)")
        return 2
    notes = [a.strip() for a in sys.argv[2:] if a.strip()]
    manifest = json.loads(VERSION_FILE.read_text(encoding="utf-8"))
    old = str(manifest.get("version", ""))
    old_build = int(manifest.get("build", 0))
    gradle_text = GRADLE.read_text(encoding="utf-8")
    match = re.search(r"versionCode\s+(\d+)", gradle_text)
    old_code = int(match.group(1)) if match else 0
    if not old:
        print("Version courante introuvable")
        return 2

    manifest["version"] = version
    manifest["build"] = old_build + 1
    manifest["releaseNotes"] = notes
    VERSION_FILE.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Notes membres : uniquement les nouveautés de CETTE version, jamais un
    # copier-coller des versions précédentes (règle 66). L'historique complet
    # reste dans update_history.json, consultable du début à la fin.
    notes_path = ROOT / "data" / "developer_notes.json"
    if notes_path.exists():
        notes_path.write_text(json.dumps({
            "title": notes[0] if notes else f"Nouveautés — v{version}",
            "notes": notes[:40],
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    history_path = ROOT / "data" / "update_history.json"
    if history_path.exists():
        try:
            history = json.loads(history_path.read_text(encoding="utf-8"))
            if not isinstance(history, list):
                history = []
        except (OSError, ValueError):
            history = []
        if not any(str(h.get("version", "")) == version for h in history):
            history.append({"version": version, "date": time.strftime("%Y-%m-%d"), "notes": notes})
            history_path.write_text(json.dumps(history, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Signal indépendant de la version (règle 48) : sans changement de noticeId,
    # les APK déjà installés ne détectent jamais la nouvelle version.
    notice_file = ROOT / "data" / "notice_id.json"
    if notice_file.exists():
        notice_file.write_text(json.dumps({
            "id": time.strftime("%Y-%m-%d") + f"-v{version}-b{old_build + 1}"
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    pairs = [
        ("mobile/www/js/app.js", f"version: '{old}', maintenance: false,", f"version: '{version}', maintenance: false,"),
        ("src/online/online_app.py", f'{{"version": "{old}", "maintenance": False}}', f'{{"version": "{version}", "maintenance": False}}'),
        ("src/online/online_app.py", f'"version": "{old}",', f'"version": "{version}",'),
        ("src/__init__.py", f'__version__ = "{old}"', f'__version__ = "{version}"'),
        ("desktop/clash_intelligence.py", f'VERSION = "{old}"', f'VERSION = "{version}"'),
        ("desktop/clash_intelligence.py", f"v{old}", f"v{version}"),
        ("mobile/android/app/build.gradle", f"versionName '{old}'", f"versionName '{version}'"),
        ("mobile/android/app/build.gradle", f"versionCode {old_code}", f"versionCode {old_code + 1}"),
        ("DOCUMENTATION_TOTALE.md", f"Version courante : {old} (build {old_build}).", f"Version courante : {version} (build {old_build + 1})."),
    ]
    for relative, before, after in pairs:
        replace(ROOT / relative, before, after)

    # Le cache du service worker doit changer à chaque version, sinon le
    # téléphone continue d'afficher une ancienne version.json.
    sw = ROOT / "mobile" / "www" / "sw.js"
    if sw.exists():
        text = sw.read_text(encoding="utf-8")
        text = re.sub(r"const CACHE = 'blackbeast-v[^']+';", f"const CACHE = 'blackbeast-v{version}';", text)
        sw.write_text(text, encoding="utf-8")

    # data.js est un artefact généré : il reprend la version depuis version.json.
    regenerated = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "export_mobile_data.py")],
        cwd=str(ROOT), capture_output=True, text=True
    )
    if regenerated.returncode != 0:
        print("Attention : régénération de data.js impossible :", regenerated.stderr.strip()[:200])

    print(f"Publié {old} -> {version} | build {old_build + 1} | versionCode {old_code + 1}")
    for note in notes:
        print("  -", note)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
