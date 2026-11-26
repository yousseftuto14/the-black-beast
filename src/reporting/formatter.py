"""Mise en forme des diagnostics et des decks proposés.

Les fonctions de conversion JSON sont réutilisées par le CLI et l'API web.
"""

from __future__ import annotations

import json
from typing import Any

from ..analysis.battle_analyzer import BattleReport
from ..analysis.deck_analyzer import DeckReport
from ..builder.deck_generator import DeckSuggestion
from ..builder.knowledge_base import KB
from ..models.schemas import PlayerProfile

LINE = "-" * 72


def build_diagnostic(
    profile: PlayerProfile,
    deck: DeckReport,
    battles: BattleReport,
) -> dict[str, Any]:
    """Construit le diagnostic complet sous forme de dictionnaire JSON."""
    return {
        "player": profile.to_dict(),
        "deckAudit": deck.to_dict(),
        "battleAnalysis": battles.to_dict(),
    }


def diagnostic_to_json(payload: dict[str, Any]) -> str:
    return json.dumps(payload, ensure_ascii=False, indent=2)


def decks_to_json(decks: list[DeckSuggestion]) -> str:
    return json.dumps([deck.to_dict() for deck in decks], ensure_ascii=False, indent=2)


def format_deck_report(deck: DeckReport) -> str:
    lines = [LINE, "AUDIT DU DECK ACTUEL", LINE]
    lines.append(f"Score : {deck.score}/100 (grade {deck.grade})")
    lines.append(f"Coût moyen : {deck.avg_elixir:.2f} élixir")
    lines.append(f"Attaque / Défense : {deck.attack} / {deck.defense} ({deck.balance})")
    lines.append(f"Cycle : {deck.cycle}")
    lines.append(f"Courbe : {deck.cost_curve}")
    lines.append(f"Win conditions : {', '.join(deck.win_conditions) or 'aucune'}")
    lines.append(f"Sorts : {', '.join(deck.spells) or 'aucun'}")
    lines.append(f"Anti-air : {len(deck.anti_air)} carte(s) -> {', '.join(deck.anti_air) or 'aucune'}")
    lines.append(f"Synergies : {len(deck.synergy_pairs)} paire(s)")

    if deck.underleveled:
        lines.append("")
        lines.append("Cartes sous-évoluées :")
        for item in deck.underleveled:
            lines.append(
                f"  - {item['name']} : niveau {item['level']}/{item['maxLevel']} "
                f"({'; '.join(item['reasons'])})"
            )

    for title, items in (("Forces", deck.strengths), ("Faiblesses", deck.weaknesses), ("Recommandations", deck.recommendations)):
        if items:
            lines.append("")
            lines.append(f"{title} :")
            lines.extend(f"  [+] {item}" if title == "Forces" else f"  [-] {item}" for item in items)
    return "\n".join(lines)


def format_diagnostic(
    profile: PlayerProfile,
    deck: DeckReport,
    battles: BattleReport,
) -> str:
    """Rendu console lisible du diagnostic complet."""
    header = [
        LINE,
        f"ANALYSE DU COMPTE - {profile.name} ({profile.tag})",
        LINE,
        f"Niveau roi : {profile.king_tower_level} | Niveau joueur : {profile.player_level}",
        f"Arène : {profile.arena or 'inconnue'} | Trophées : {profile.trophies} (record {profile.best_trophies})",
        f"Clan : {profile.clan or 'aucun'} | Collection : {len(profile.cards)} cartes",
    ]
    battle_lines = [LINE, "HISTORIQUE DES COMBATS", LINE]
    if battles.total == 0:
        battle_lines.append("Aucun combat récent.")
        for item in battles.recommendations:
            battle_lines.append(f"  [-] {item}")
    else:
        battle_lines.append(
            f"Matchs : {battles.total} | V : {battles.wins} | D : {battles.losses} "
            f"| N : {battles.draws} | Winrate : {battles.winrate:.1f}%"
        )
        battle_lines.append(
            f"Couronnes : {battles.avg_crowns_for:.2f} marquées / {battles.avg_crowns_against:.2f} encaissées"
        )
        battle_lines.append(f"Forme récente : {' '.join(battles.recent_form)}")
        battle_lines.append(
            f"Séries : {battles.longest_win_streak} victoire(s) / {battles.longest_loss_streak} défaite(s)"
        )
        if battles.favorite_archetypes:
            battle_lines.append(
                "Archétypes adverses : "
                + ", ".join(
                    f"{item['label']} ({item['seenIn']})" for item in battles.favorite_archetypes
                )
            )
        if battles.problematic_matchups:
            battle_lines.append("")
            battle_lines.append("Matchups difficiles :")
            for item in battles.problematic_matchups:
                battle_lines.append(
                    f"  - {item['name']} : {item['losses']} défaite(s) sur {item['seenIn']} rencontre(s)"
                    + (
                        f" -> réponses : {', '.join(item['counterSuggestions'])}"
                        if item["counterSuggestions"]
                        else ""
                    )
                )
        if battles.recommendations:
            battle_lines.append("")
            battle_lines.append("Recommandations :")
            battle_lines.extend(f"  [-] {item}" for item in battles.recommendations)

    return "\n\n".join(
        ["\n".join(header), format_deck_report(deck), "\n".join(battle_lines)]
    )


def format_decks(decks: list[DeckSuggestion]) -> str:
    if not decks:
        return "Aucun deck généré."
    blocks: list[str] = []
    for index, deck in enumerate(decks, start=1):
        lines = [
            LINE,
            f"DECK {index} - {deck.name} (score {deck.score}/100)",
            LINE,
            f"Coût moyen : {deck.avg_elixir:.2f} élixir | Archétype : {deck.archetype}",
            "Cartes :",
        ]
        for card in sorted(deck.cards, key=lambda c: (KB.elixir(c.key), c.key)):
            evo = " [évo]" if card.is_evolved else ""
            lines.append(
                f"  - {card.name:<20} {KB.elixir(card.key)} elixir  "
                f"niveau {card.level}/{card.max_level}{evo}"
            )
        lines.append("")
        lines.append(f"Plan de jeu : {deck.plan}")
        lines.append("Synergies :")
        lines.extend(f"  [+] {item}" for item in deck.synergies)
        lines.append("Faiblesses :")
        lines.extend(f"  [-] {item}" for item in deck.weaknesses)
        lines.append("Pourquoi ce deck :")
        lines.extend(f"  * {item}" for item in deck.reasons)
        lines.append("Justification des 8 cartes :")
        lines.extend(f"  * {item}" for item in deck.detailed_reasons)
        lines.append("Niveau de jeu :")
        lines.append(f"  {deck.skill_note}")
        if deck.warnings:
            lines.append("Attention :")
            lines.extend(f"  ! {item}" for item in deck.warnings)
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks)
