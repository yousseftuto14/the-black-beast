"""Récupère le vrai profil d'un joueur et le stocke en snapshot local.

    python scripts/export_real_profile.py [#TAG]

Le fichier ``data/live_snapshot.json`` est ensuite utilisé par
``src/api/sample_data.py`` pour le mode démo et l' APK : l'application affiche
donc les vraies statistiques sans dépendre du réseau.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.api.client import ClashRoyaleClient

TAG = sys.argv[1] if len(sys.argv) > 1 else "#QGRJ0CY"
OUT = ROOT / "data" / "live_snapshot.json"

with ClashRoyaleClient() as client:
    snapshot = {
        "tag": client.normalize_tag(TAG),
        "player": client.get_player(TAG),
        "battles": client.get_battlelog(TAG),
        "catalog": client.get_cards(),
    }

OUT.parent.mkdir(exist_ok=True)
OUT.write_text(json.dumps(snapshot, ensure_ascii=False), encoding="utf-8")
player = snapshot["player"]
print(f"OK {OUT.relative_to(ROOT)}")
print(
    f"  {player.get('name')} · {player.get('trophies')} trophées · "
    f"roi {player.get('kingTowerLevel')} · {len(snapshot['battles'])} combats · "
    f"{len(snapshot['catalog'])} cartes"
)
