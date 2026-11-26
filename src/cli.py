"""Interface en ligne de commande.

Sépare volontairement l'acquisition des données, le calcul métier et
l'affichage : cette couche ne fait qu'orchestrer les modules.
"""

from __future__ import annotations

import argparse
import sys
from typing import Any

from .api.exceptions import ClashRoyaleError
from .analysis import analyze_battles, analyze_deck
from .builder import DeckGenerator, KB
from .config import settings
from .models.schemas import PlayerProfile, parse_battlelog, parse_catalog, to_key
from .reporting import (
    build_diagnostic,
    decks_to_json,
    diagnostic_to_json,
    format_decks,
    format_diagnostic,
)


def _make_client(offline: bool) -> Any:
    if offline:
        from .api.mock_client import ClashRoyaleMockClient

        return ClashRoyaleMockClient()
    from .api.client import ClashRoyaleClient

    return ClashRoyaleClient()


def _load(tag: str, offline: bool, with_battles: bool = True) -> tuple[PlayerProfile, dict, list]:
    with _make_client(offline) as client:
        raw_player = client.get_player(tag)
        raw_cards = client.get_cards()
        raw_battles = client.get_battlelog(tag) if with_battles else []
    return (
        PlayerProfile.from_dict(raw_player),
        parse_catalog(raw_cards),
        parse_battlelog(raw_battles),
    )


def cmd_analyze(args: argparse.Namespace) -> int:
    profile, catalog, battles_raw = _load(args.tag, args.offline, with_battles=not args.no_battles)
    kb = KB.with_catalog(catalog)
    deck_report = analyze_deck(profile.current_deck, profile, kb=kb)
    battle_report = analyze_battles(battles_raw, kb=kb)
    if args.json:
        print(diagnostic_to_json(build_diagnostic(profile, deck_report, battle_report)))
    else:
        print(format_diagnostic(profile, deck_report, battle_report))
    return 0


def cmd_decks(args: argparse.Namespace) -> int:
    profile, catalog, _ = _load(args.tag, args.offline, with_battles=False)
    generator = DeckGenerator(profile.cards, catalog, kb=KB.with_catalog(catalog))
    decks = generator.generate(
        locked=args.lock or [],
        excluded=args.exclude or [],
        count=args.count,
        strategy=args.strategy,
    )
    print(decks_to_json(decks) if args.json else format_decks(decks))
    return 0


def cmd_cards(args: argparse.Namespace) -> int:
    with _make_client(args.offline) as client:
        catalog = parse_catalog(client.get_cards())
    names = sorted(card["name"] for card in catalog.values())
    if args.search:
        needle = to_key(args.search)
        names = [name for name in names if needle in to_key(name)]
    print(f"{len(names)} carte(s) dans le catalogue :")
    for name in names:
        print(f"  - {name}")
    return 0


def cmd_config(args: argparse.Namespace) -> int:
    from .api.cache import FileCache

    cache = FileCache(settings.cache_dir, settings.cache_ttl, settings.cache_enabled)
    print("Configuration :")
    print(f"  Token API        : {'present' if settings.has_token else 'ABSENT (voir .env.example)'}")
    print(f"  URL de base      : {settings.base_url}")
    print(f"  Timeout          : {settings.timeout}s")
    print(f"  Tentatives max   : {settings.max_retries}")
    print(f"  Cache            : {'actif' if settings.cache_enabled else 'désactivé'} ({settings.cache_dir})")
    stats = cache.stats()
    print(f"  Entrées en cache : {stats['entries']} ({stats['size_bytes']} octets)")
    return 0


def cmd_cache(args: argparse.Namespace) -> int:
    from .api.cache import FileCache

    cache = FileCache(settings.cache_dir, settings.cache_ttl, settings.cache_enabled)
    if args.clear:
        removed = cache.clear()
        print(f"{removed} entrée(s) supprimée(s).")
    else:
        stats = cache.stats()
        print(f"{stats['entries']} entrée(s), {stats['size_bytes']} octets dans {settings.cache_dir}.")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cr-ai",
        description="Analyseur de compte et générateur de decks Clash Royale.",
    )
    parser.add_argument(
        "--offline", action="store_true", help="utiliser les données fictives intégrées (aucun token requis)"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    analyze = sub.add_parser("analyze", help="auditer le profil, le deck et les combats")
    analyze.add_argument("tag", help="tag joueur, ex. #QGRJ0CY")
    analyze.add_argument("--offline", action="store_true", default=argparse.SUPPRESS, help="données fictives")
    analyze.add_argument("--json", action="store_true", help="sortie JSON structurée")
    analyze.add_argument("--no-battles", action="store_true", help="ignorer le battlelog")
    analyze.set_defaults(func=cmd_analyze)

    decks = sub.add_parser("decks", help="générer des decks optimisés")
    decks.add_argument("tag", help="tag joueur, ex. #QGRJ0CY")
    decks.add_argument("--offline", action="store_true", default=argparse.SUPPRESS, help="données fictives")
    decks.add_argument("--lock", nargs="*", default=[], metavar="CARTE", help="cartes obligatoires (clés snake_case)")
    decks.add_argument("--exclude", nargs="*", default=[], metavar="CARTE", help="cartes à exclure")
    decks.add_argument("--count", type=int, default=3, help="nombre de decks (défaut : 3)")
    decks.add_argument(
        "--strategy",
        default=None,
        help="archétype cible : cycle, beatdown, control, siege, bridge_spam, miner_chip...",
    )
    decks.add_argument("--json", action="store_true", help="sortie JSON structurée")
    decks.set_defaults(func=cmd_decks)

    cards = sub.add_parser("cards", help="afficher le catalogue des cartes")
    cards.add_argument("--offline", action="store_true", default=argparse.SUPPRESS, help="données fictives")
    cards.add_argument("--search", default="", help="filtrer par nom")
    cards.set_defaults(func=cmd_cards)

    config = sub.add_parser("config", help="afficher la configuration et l'état du cache")
    config.set_defaults(func=cmd_config)

    cache = sub.add_parser("cache", help="gérer le cache local")
    cache.add_argument("--clear", action="store_true", help="vider le cache")
    cache.set_defaults(func=cmd_cache)
    return parser


def main(argv: list[str] | None = None) -> int:
    # Rendu UTF-8 fiable des caractères français sur Windows.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8")
            except (ValueError, OSError):
                pass

    parser = build_parser()
    args = parser.parse_args(argv)
    # Le drapeau global doit aussi être visible depuis les sous-commandes.
    if not hasattr(args, "offline"):
        args.offline = False
    try:
        return int(args.func(args))
    except ClashRoyaleError as exc:
        print(f"Erreur API : {exc}", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nInterrompu.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
