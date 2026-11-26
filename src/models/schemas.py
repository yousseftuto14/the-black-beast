"""Normalisation des payloads JSON de l'API en objets Python stables.

L'API pouvant ajouter/retirer des champs selon les versions, tous les accès
sont défensifs (valeurs par défaut).
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Iterable

from .french_names import french_name


def to_key(name: str) -> str:
    """Convertit un nom de carte en clé snake_case stable.

    ``"Hog Rider"`` -> ``"hog_rider"``, ``"X-Bow"`` -> ``"x_bow"``.
    """
    return re.sub(r"[^a-z0-9]+", "_", str(name).lower()).strip("_")


def _first(data: dict[str, Any], *keys: str, default: Any = None) -> Any:
    for key in keys:
        if key in data and data[key] is not None:
            return data[key]
    return default


def _as_int(value: Any, default: int = 0) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


def _card_name(raw: Any) -> str:
    if isinstance(raw, dict):
        return str(_first(raw, "name", "key", default=""))
    return str(raw)


@dataclass(frozen=True)
class OwnedCard:
    """Carte possédée par le joueur (collection ou deck actuel)."""

    id: int
    name: str
    key: str
    level: int
    max_level: int
    evolution_level: int = 0

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "OwnedCard":
        english_name = str(_first(raw, "name", default=""))
        key = to_key(english_name)
        name = french_name(key)
        max_level = _as_int(_first(raw, "maxLevel", "max_level"), 15)
        return cls(
            id=_as_int(_first(raw, "id"), 0),
            name=name,
            key=key,
            level=_as_int(_first(raw, "level"), 1) or 1,
            max_level=max_level or 15,
            evolution_level=_as_int(_first(raw, "evolutionLevel", "evolution_level"), 0),
        )

    @property
    def is_evolved(self) -> bool:
        return self.evolution_level > 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "key": self.key,
            "level": self.level,
            "maxLevel": self.max_level,
            "evolutionLevel": self.evolution_level,
        }


@dataclass
class PlayerProfile:
    """Profil joueur + collection + deck actuel."""

    tag: str
    name: str
    king_tower_level: int
    player_level: int
    trophies: int
    best_trophies: int
    arena: str
    clan: str
    cards: list[OwnedCard] = field(default_factory=list)
    current_deck: list[OwnedCard] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "PlayerProfile":
        arena = _first(data, "arena", default={}) or {}
        clan = _first(data, "clan", default={}) or {}
        cards = [_parse_card(c) for c in (_first(data, "cards", default=[]) or [])]
        deck = [_parse_card(c) for c in (_first(data, "currentDeck", "current_deck", default=[]) or [])]
        return cls(
            tag=str(_first(data, "tag", default="")),
            name=str(_first(data, "name", default="")),
            king_tower_level=_as_int(_first(data, "kingTowerLevel", "king_tower_level")),
            player_level=_as_int(_first(data, "playerLevel", "expLevel", "level")),
            trophies=_as_int(_first(data, "trophies")),
            best_trophies=_as_int(_first(data, "bestTrophies", "best_trophies")),
            arena=str(_first(arena, "name", default="")),
            clan=str(_first(clan, "name", default="")),
            cards=[c for c in cards if c is not None],
            current_deck=[c for c in deck if c is not None],
        )

    def owned_by_key(self) -> dict[str, OwnedCard]:
        return {card.key: card for card in self.cards}

    def to_dict(self) -> dict[str, Any]:
        return {
            "tag": self.tag,
            "name": self.name,
            "kingTowerLevel": self.king_tower_level,
            "playerLevel": self.player_level,
            "trophies": self.trophies,
            "bestTrophies": self.best_trophies,
            "arena": self.arena,
            "clan": self.clan,
            "currentDeck": [c.to_dict() for c in self.current_deck],
            "collectionSize": len(self.cards),
        }


@dataclass
class Battle:
    """Combat simplifié (team / opponent / résultat / decks)."""

    time: str
    mode: str
    result: str
    crowns: int
    opponent_crowns: int
    team_cards: list[str] = field(default_factory=list)
    opponent_cards: list[str] = field(default_factory=list)
    opponent_tag: str = ""

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "Battle":
        mode = _first(raw, "gameMode", "game_mode", default={}) or {}
        team = (_first(raw, "team", default=[]) or [])
        opponents = (_first(raw, "opponent", default=[]) or [])
        own = team[0] if team and isinstance(team[0], dict) else {}
        foe = opponents[0] if opponents and isinstance(opponents[0], dict) else {}
        crowns = _as_int(_first(own, "crowns"))
        opponent_crowns = _as_int(_first(foe, "crowns"))
        # Depuis 2026, l'API ne renvoie plus "result" : on le déduit des couronnes.
        result = str(_first(raw, "result", default="")).lower()
        if not result:
            result = "win" if crowns > opponent_crowns else "loss" if crowns < opponent_crowns else "draw"
        return cls(
            time=str(_first(raw, "battleTime", "battle_time", default="")),
            mode=str(_first(mode, "name", default="")),
            result=result,
            crowns=crowns,
            opponent_crowns=opponent_crowns,
            team_cards=[to_key(_card_name(c)) for c in (
                _first(own, "cards", "deck", default=[]) or []
            )],
            opponent_cards=[to_key(_card_name(c)) for c in (
                _first(foe, "cards", "deck", default=[]) or []
            )],
            opponent_tag=str(_first(foe, "tag", default="")),
        )

    @property
    def is_win(self) -> bool:
        return self.result == "win"

    def to_dict(self) -> dict[str, Any]:
        return {
            "time": self.time,
            "mode": self.mode,
            "result": self.result,
            "crowns": self.crowns,
            "opponentCrowns": self.opponent_crowns,
            "teamCards": self.team_cards,
            "opponentCards": self.opponent_cards,
        }


def _parse_card(raw: Any) -> OwnedCard | None:
    if not isinstance(raw, dict) or not _first(raw, "name"):
        return None
    return OwnedCard.from_dict(raw)


def parse_catalog(raw_cards: Any) -> dict[str, dict[str, Any]]:
    """Indexe le catalogue par clé de carte.

    Accepte aussi bien une liste qu'une enveloppe ``{"items": [...]}``
    (format utilisé par l'API depuis 2026).
    """
    if isinstance(raw_cards, dict):
        raw_cards = raw_cards.get("items", []) or []
    catalog: dict[str, dict[str, Any]] = {}
    for raw in raw_cards:
        if not isinstance(raw, dict):
            continue
        name = str(_first(raw, "name", default=""))
        if not name:
            continue
        elixir = _as_int(_first(raw, "elixirCost", "elixir"), 0) or None
        key = to_key(name)
        catalog[key] = {
            "id": _as_int(_first(raw, "id")),
            "name": name,
            "fr": french_name(key),
            "key": key,
            "max_level": _as_int(_first(raw, "maxLevel", "max_level"), 15),
            "elixir": elixir,
            "rarity": str(_first(raw, "rarity", default="")),
            "max_evolution_level": _as_int(_first(raw, "maxEvolutionLevel", "max_evolution_level"), 0),
        }
    return catalog


def parse_battlelog(raw_battles: Iterable[dict[str, Any]]) -> list[Battle]:
    return [Battle.from_dict(b) for b in raw_battles if isinstance(b, dict)]
