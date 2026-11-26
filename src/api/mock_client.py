"""Client fictif respectant la même interface que :class:`ClashRoyaleClient`.

Utilisé par le mode ``--offline`` et les tests : aucune clé API, aucun réseau.
"""

from __future__ import annotations

import re
from typing import Any

from . import sample_data
from .exceptions import InvalidTagError


class ClashRoyaleMockClient:
    """Source de données locale, interchangeable avec le client réel."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        pass

    def normalize_tag(self, tag: str) -> str:
        cleaned = "".join(ch for ch in str(tag).strip().upper() if not ch.isspace())
        if not cleaned.startswith("#"):
            cleaned = "#" + cleaned
        if not re.fullmatch(r"#[0-9A-Z]{3,12}", cleaned):
            raise InvalidTagError(f"Tag joueur invalide : {tag!r}.")
        return cleaned

    def get_cards(self) -> list[dict[str, Any]]:
        return sample_data.catalog()

    def get_player(self, tag: str) -> dict[str, Any]:
        data = sample_data.player()
        data["tag"] = self.normalize_tag(tag)
        return data

    def get_battlelog(self, tag: str) -> list[dict[str, Any]]:
        return sample_data.battlelog()

    def close(self) -> None:
        pass

    def __enter__(self) -> "ClashRoyaleMockClient":
        return self

    def __exit__(self, *args: object) -> None:
        self.close()
