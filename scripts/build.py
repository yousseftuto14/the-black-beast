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

    # La musique d'ambiance doit être embarquée dans les assets natifs : le
    # projet Android inclut tout mobile/www via assets.srcDirs, donc aucun
    # téléchargement réseau n'est nécessaire pendant la lecture (règle 128).
    audio = ROOT / "mobile" / "www" / "audio" / "golden-beast-ambient.weba"
    end_sound = ROOT / "mobile" / "www" / "audio" / "update-complete.wav"
    gradle = ROOT / "mobile" / "android" / "app" / "build.gradle"
    for local_audio, min_size in ((audio, 100_000), (end_sound, 1_000)):
        if not local_audio.exists() or local_audio.stat().st_size < min_size:
            print("Audio local manquant ou invalide : " + str(local_audio.relative_to(ROOT)))
            return 1
    if not gradle.exists() or "assets.srcDirs" not in gradle.read_text(encoding="utf-8", errors="replace"):
        print("Assets Android non configurés pour embarquer mobile/www.")
        return 1

    manifest = json.loads((ROOT / "mobile" / "www" / "version.json").read_text(encoding="utf-8"))
    print(
        f"OK build : {len(sources)} sources Python compilées, "
        f"version {manifest.get('version')} build {manifest.get('build')}, "
        f"audio local embarqué ({audio.stat().st_size} octets), "
        f"son de fin local ({end_sound.stat().st_size} octets)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
