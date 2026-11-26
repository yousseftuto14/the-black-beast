"""Présentation des résultats (JSON structuré + affichage console)."""

from .formatter import (
    build_diagnostic,
    diagnostic_to_json,
    decks_to_json,
    format_deck_report,
    format_decks,
    format_diagnostic,
)

__all__ = [
    "build_diagnostic",
    "decks_to_json",
    "diagnostic_to_json",
    "format_deck_report",
    "format_decks",
    "format_diagnostic",
]
