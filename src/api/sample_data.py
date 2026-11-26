"""Jeu de données fictif et réaliste pour les tests et le mode ``--offline``.

Il reproduit la forme des réponses de l'API officielle sans nécessiter de
token ni de réseau.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

# Snapshot du vrai compte (généré par scripts/export_real_profile.py).
# S'il est présent, le mode démo reflète exactement le profil réel.
SNAPSHOT_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "live_snapshot.json"


def _snapshot() -> dict[str, Any] | None:
    try:
        if SNAPSHOT_PATH.exists():
            return json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        pass
    return None

# (nom affiché, niveau max)
CATALOG: list[tuple[str, int]] = [
    ("Hog Rider", 16), ("Giant", 16), ("Golem", 16), ("Lava Hound", 16),
    ("Balloon", 16), ("Mortar", 16), ("X-Bow", 16), ("Royal Giant", 16),
    ("Battle Ram", 16), ("Ram Rider", 16), ("Miner", 16), ("Graveyard", 16),
    ("PEKKA", 16), ("Sparky", 16), ("Prince", 16), ("Dark Prince", 16),
    ("Giant Skeleton", 16), ("Wall Breakers", 16), ("Royal Hogs", 16),
    ("Musketeer", 16), ("Witch", 16), ("Wizard", 16), ("Baby Dragon", 16),
    ("Executioner", 16), ("Archers", 16), ("Spear Goblins", 16),
    ("Dart Goblin", 16), ("Flying Machine", 16), ("Mega Minion", 16),
    ("Minion Horde", 16), ("Minions", 16), ("Bats", 16), ("Goblin Gang", 16),
    ("Skeleton Army", 16), ("Electro Wizard", 16), ("Ice Wizard", 16),
    ("Firecracker", 16), ("Royal Recruits", 16), ("Mega Knight", 16),
    ("Bandit", 16), ("Fisherman", 16), ("Elite Barbarians", 16),
    ("Barbarians", 16), ("Valkyrie", 16), ("Knight", 16), ("Ice Golem", 16),
    ("Lumberjack", 16), ("Guards", 16), ("Goblins", 16), ("Skeletons", 16),
    ("Ice Spirit", 14), ("Fire Spirit", 14), ("Cannon", 16), ("Tesla", 16),
    ("Bomb Tower", 16), ("Inferno Tower", 16), ("Tombstone", 16),
    ("Goblin Cage", 16), ("Goblin Hut", 16), ("Barbarian Hut", 16),
    ("Furnace", 16), ("Elixir Collector", 16),
    ("Fireball", 16), ("Zap", 16), ("Arrows", 16), ("The Log", 16),
    ("Lightning", 16), ("Rocket", 16), ("Poison", 16), ("Freeze", 16),
    ("Earthquake", 16), ("Rage", 16), ("Heal", 16), ("Mirror", 16),
    ("Clone", 16), ("Tornado", 16), ("Giant Snowball", 16), ("Void", 16),
]

CURRENT_DECK = [
    "Hog Rider", "Musketeer", "Cannon", "Ice Golem",
    "Ice Spirit", "Skeletons", "Fireball", "The Log",
]

# Niveaux spécifiques ; le reste prend une valeur par défaut.
LEVELS: dict[str, int] = {
    "Hog Rider": 16, "Musketeer": 16, "Cannon": 16, "Ice Golem": 16,
    "Ice Spirit": 16, "Skeletons": 16, "Fireball": 16, "The Log": 16,
    "Giant": 15, "Golem": 15, "Balloon": 15, "Miner": 16, "Royal Giant": 15,
    "Graveyard": 15, "PEKKA": 16, "Lava Hound": 15, "Mortar": 15, "X-Bow": 15,
    "Executioner": 16, "Baby Dragon": 16, "Electro Wizard": 15,
    "Inferno Tower": 16, "Tesla": 16, "Bats": 16, "Goblin Gang": 16,
    "Skeleton Army": 15, "Firecracker": 15, "Mega Minion": 16,
}
EVOLUTIONS: dict[str, int] = {
    "Fireball": 2, "Hog Rider": 2, "Bats": 1, "Musketeer": 1,
    "Cannon": 1, "Skeletons": 1, "Ice Spirit": 1,
}

# (résultat, crowns équipe, crowns adversaire, win conditions adverses, mode)
BATTLES: list[tuple[str, int, int, list[str], str]] = [
    ("win", 3, 1, ["Giant", "Mini P.E.K.K.A"], "Ladder"),
    ("win", 3, 0, ["Hog Rider", "Musketeer"], "Ladder"),
    ("loss", 1, 3, ["Golem", "Baby Dragon"], "Ladder"),
    ("win", 2, 1, ["Miner", "Poison"], "Ladder"),
    ("loss", 0, 3, ["Royal Giant", "Fisherman"], "Ladder"),
    ("win", 3, 2, ["Balloon", "Lava Hound"], "Ladder"),
    ("loss", 1, 2, ["Graveyard", "Tornado"], "Ladder"),
    ("win", 3, 1, ["Hog Rider", "Fireball"], "Ladder"),
    ("loss", 2, 3, ["PEKKA", "Battle Ram"], "Ladder"),
    ("win", 3, 0, ["X-Bow", "Tesla"], "Ladder"),
    ("loss", 1, 3, ["Golem", "Lightning"], "Ladder"),
    ("win", 3, 2, ["Royal Hogs", "Heal"], "Ladder"),
]


def _key(name: str) -> str:
    import re

    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def _card_id(name: str) -> int:
    return 260000000 + (sum(ord(c) for c in name) % 90000) * 10


def catalog() -> list[dict[str, Any]]:
    snapshot = _snapshot()
    if snapshot and snapshot.get("catalog"):
        return snapshot["catalog"]
    return [
        {"id": _card_id(name), "name": name, "maxLevel": max_level, "iconUrls": {}}
        for name, max_level in CATALOG
    ]


def _card(name: str, level: int | None = None) -> dict[str, Any]:
    max_level = dict(CATALOG).get(name, 15)
    return {
        "id": _card_id(name),
        "name": name,
        "level": level if level is not None else LEVELS.get(name, 9),
        "maxLevel": max_level,
        "evolutionLevel": EVOLUTIONS.get(name, 0),
    }


def player() -> dict[str, Any]:
    snapshot = _snapshot()
    if snapshot and snapshot.get("player"):
        return dict(snapshot["player"])
    return {
        "tag": "#QGRJ0CY",
        "name": "Youssef",
        "kingTowerLevel": 16,
        "playerLevel": 16,
        "trophies": 14000,
        "bestTrophies": 14380,
        "arena": {"id": 72000032, "name": "Spirit Square"},
        "clan": {"name": "Royal Legends", "tag": "#CLAN42"},
        "cards": [_card(name) for name, _ in CATALOG],
        "currentDeck": [_card(name) for name in CURRENT_DECK],
        "currentFavoriteCard": _card("Hog Rider"),
    }


def battlelog() -> list[dict[str, Any]]:
    snapshot = _snapshot()
    if snapshot and snapshot.get("battles"):
        return list(snapshot["battles"])
    battles = []
    for index, (result, crowns, opp_crowns, opp_cards, mode) in enumerate(BATTLES):
        deck = [_card(name) for name in CURRENT_DECK]
        battles.append(
            {
                "battleTime": f"202611{24 - index // 4:02d}T{1200 + index:04d}00.000Z",
                "gameMode": {"id": 1, "name": mode},
                "result": result,
                "team": [
                    {
                        "tag": "#QGRJ0CY",
                        "crowns": crowns,
                        "deck": deck,
                    }
                ],
                "opponent": [
                    {
                        "tag": f"#OPP{index:04d}",
                        "crowns": opp_crowns,
                        "deck": [_card(name) for name in opp_cards]
                        + [_card("Musketeer"), _card("Fireball"), _card("The Log")],
                    }
                ],
            }
        )
    return battles
