"""Génère tous les rapports de démonstration dans le dossier ``sorties/``.

Utile pour consulter les résultats sans lancer le CLI ou le serveur web.
"""

from __future__ import annotations

import io
from contextlib import redirect_stdout
from pathlib import Path

from src.cli import main

OUTPUT_DIR = Path(__file__).resolve().parent / "sorties"


def generate(args: list[str], filename: str) -> None:
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        code = main(args)
    if code != 0:
        raise SystemExit(f"Échec pour {filename} (code {code}).")
    path = OUTPUT_DIR / filename
    path.write_text(buffer.getvalue(), encoding="utf-8")
    print(f"OK  {path.name}  ({len(buffer.getvalue())} caractères)")


def main_all() -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    generate(["--offline", "analyze", "#QGRJ0CY"], "rapport_analyse.txt")
    generate(["--offline", "analyze", "#QGRJ0CY", "--json"], "diagnostic.json")
    generate(["--offline", "decks", "#QGRJ0CY", "--lock", "hog_rider"], "decks_proposes.txt")
    generate(
        ["--offline", "decks", "#QGRJ0CY", "--lock", "hog_rider", "--json"],
        "decks.json",
    )
    print(f"\nTous les rapports sont dans : {OUTPUT_DIR}")


if __name__ == "__main__":
    main_all()
