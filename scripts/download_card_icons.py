"""Télécharge toutes les icônes de cartes (et évolutions) depuis l'API officielle.

Les fichiers sont enregistrés dans ``mobile/www/assets/cards/`` sous la clé
snake_case de la carte, puis référencés par ``icons.json``. L'APK peut ainsi
afficher les vraies cartes sans connexion réseau.

    python scripts/download_card_icons.py
"""

from __future__ import annotations

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.api.client import ClashRoyaleClient
from src.models.schemas import to_key

OUT = ROOT / "mobile" / "www" / "assets" / "cards"
INDEX = ROOT / "mobile" / "www" / "js" / "icons.json"
INDEX_JS = ROOT / "mobile" / "www" / "js" / "icons.js"

with ClashRoyaleClient() as client:
    cards = client.get_cards()

jobs: list[tuple[str, str, str]] = []
for card in cards:
    key = to_key(card.get("name", ""))
    icons = card.get("iconUrls") or {}
    medium = icons.get("medium")
    evolution = icons.get("evolutionMedium")
    hero = icons.get("heroMedium")
    if medium:
        jobs.append((key, medium, ""))
    if evolution:
        jobs.append((key, evolution, "_evo"))
    if hero:
        jobs.append((key, hero, "_hero"))

OUT.mkdir(parents=True, exist_ok=True)


def download(job: tuple[str, str, str]) -> tuple[str, bool]:
    key, url, suffix = job
    filename = f"{key}{suffix}.png"
    path = OUT / filename
    if path.exists() and path.stat().st_size > 100:
        return filename, True
    try:
        response = requests.get(url, timeout=25)
        response.raise_for_status()
        path.write_bytes(response.content)
        return filename, True
    except Exception:
        return filename, False


with ThreadPoolExecutor(max_workers=12) as pool:
    results = list(pool.map(download, jobs))

failed = [name for name, ok in results if not ok]
names = {to_key(card.get("name", "")): card.get("name", "") for card in cards}
variants: dict[str, dict[str, bool]] = {}
for key, _url, suffix in jobs:
    variants.setdefault(key, {"evo": False, "hero": False})
    if suffix == "_evo":
        variants[key]["evo"] = True
    if suffix == "_hero":
        variants[key]["hero"] = True
base_keys = sorted(variants)
entries = [
    {
        "key": key,
        "name": names.get(key, key.replace("_", " ").title()),
        "evo": variants[key]["evo"],
        "hero": variants[key]["hero"],
    }
    for key in base_keys
]
INDEX.parent.mkdir(parents=True, exist_ok=True)
INDEX.write_text(json.dumps(entries, ensure_ascii=False), encoding="utf-8")
INDEX_JS.write_text(
    "/* Généré par scripts/download_card_icons.py - icônes officielles Clash Royale. */\n"
    "window.CR_ICONS = " + json.dumps(entries, ensure_ascii=False, separators=(",", ":")) + ";\n",
    encoding="utf-8",
)

ok_count = sum(1 for _, ok in results if ok)
print(f"OK {ok_count}/{len(jobs)} icônes dans {OUT.relative_to(ROOT)}")
print(f"OK {len(base_keys)} cartes référencées dans {INDEX.relative_to(ROOT)}")
if failed:
    print(f"Échecs ({len(failed)}) : {', '.join(failed[:8])}")
