"""Analyse du battlelog : régularité, winrate et matchups problématiques."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import Any

from ..builder.knowledge_base import KB, KnowledgeBase
from ..models.schemas import Battle


@dataclass
class BattleReport:
    """Diagnostic structuré des combats récents."""

    total: int = 0
    wins: int = 0
    losses: int = 0
    draws: int = 0
    winrate: float = 0.0
    avg_crowns_for: float = 0.0
    avg_crowns_against: float = 0.0
    recent_form: list[str] = field(default_factory=list)
    longest_win_streak: int = 0
    longest_loss_streak: int = 0
    opponent_win_conditions: list[dict[str, Any]] = field(default_factory=list)
    problematic_matchups: list[dict[str, Any]] = field(default_factory=list)
    favorite_archetypes: list[dict[str, Any]] = field(default_factory=list)
    recommendations: list[str] = field(default_factory=list)
    consistency: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {
            "total": self.total,
            "wins": self.wins,
            "losses": self.losses,
            "draws": self.draws,
            "winrate": round(self.winrate, 1),
            "avgCrownsFor": round(self.avg_crowns_for, 2),
            "avgCrownsAgainst": round(self.avg_crowns_against, 2),
            "recentForm": self.recent_form,
            "longestWinStreak": self.longest_win_streak,
            "longestLossStreak": self.longest_loss_streak,
            "opponentWinConditions": self.opponent_win_conditions,
            "problematicMatchups": self.problematic_matchups,
            "favoriteArchetypes": self.favorite_archetypes,
            "recommendations": self.recommendations,
            "consistency": self.consistency,
        }


def analyze_battles(battles: list[Battle], kb: KnowledgeBase = KB) -> BattleReport:
    """Analyse les combats et retourne un diagnostic structuré."""
    report = BattleReport()
    report.total = len(battles)
    if not battles:
        report.recommendations.append(
            "Historique vide : jouez quelques matchs pour obtenir une analyse des matchups."
        )
        return report

    report.wins = sum(1 for battle in battles if battle.result == "win")
    report.losses = sum(1 for battle in battles if battle.result == "loss")
    report.draws = report.total - report.wins - report.losses
    report.winrate = 100 * report.wins / report.total
    report.avg_crowns_for = sum(b.crowns for b in battles) / report.total
    report.avg_crowns_against = sum(b.opponent_crowns for b in battles) / report.total
    report.recent_form = [b.result for b in battles[-5:]]

    # Séries
    best_win = current_win = 0
    best_loss = current_loss = 0
    for battle in battles:
        if battle.result == "win":
            current_win += 1
            current_loss = 0
        elif battle.result == "loss":
            current_loss += 1
            current_win = 0
        else:
            current_win = current_loss = 0
        best_win = max(best_win, current_win)
        best_loss = max(best_loss, current_loss)
    report.longest_win_streak = best_win
    report.longest_loss_streak = best_loss

    # Win conditions adverses les plus fréquentes
    wc_counter: Counter[str] = Counter()
    wc_losses: Counter[str] = Counter()
    archetype_counter: Counter[str] = Counter()
    for battle in battles:
        foe_keys = set(battle.opponent_cards)
        for key in foe_keys:
            if kb.is_win_condition(key):
                wc_counter[key] += 1
                if battle.result == "loss":
                    wc_losses[key] += 1
        for archetype in kb.dominant_archetypes(foe_keys, limit=1):
            archetype_counter[archetype] += 1

    for key, count in wc_counter.most_common(5):
        report.opponent_win_conditions.append(
            {
                "key": key,
                "name": key.replace("_", " ").title(),
                "seenIn": count,
                "lossesAgainst": wc_losses[key],
                "lossRate": round(100 * wc_losses[key] / count, 1),
            }
        )

    for archetype, count in archetype_counter.most_common(3):
        report.favorite_archetypes.append(
            {"archetype": archetype, "label": kb.archetype_label(archetype), "seenIn": count}
        )

    # Matchups problématiques : surtout les défaites répétées.
    problematic = sorted(
        wc_counter.items(),
        key=lambda item: (-wc_losses[item[0]], -item[1] / report.total, item[0]),
    )
    for key, count in problematic[:3]:
        if wc_losses[key] == 0:
            continue
        report.problematic_matchups.append(
            {
                "key": key,
                "name": key.replace("_", " ").title(),
                "losses": wc_losses[key],
                "seenIn": count,
                "counterSuggestions": [
                    threat.replace("_", " ").title()
                    for threat in sorted(kb.get(key).weak_to)[:3]
                ],
            }
        )

    # Recommandations
    if report.winrate >= 60:
        report.recommendations.append("Bonne régularité : conservez votre deck et affinez les matchups difficiles.")
    elif report.winrate < 45:
        report.recommendations.append(
            f"Winrate de {report.winrate:.0f}% : envisagez un deck plus rapide ou une seule win condition claire."
        )
    if report.avg_crowns_for < 1.5:
        report.recommendations.append("Peu de couronnes marquées : améliorez la conversion de vos pushes.")
    if report.avg_crowns_against > 1.8:
        report.recommendations.append("Défense perméable : renforcez les réponses anti-air et anti-tank.")
    for matchup in report.problematic_matchups[:2]:
        counters = ", ".join(matchup["counterSuggestions"]) or "une défense ciblée"
        report.recommendations.append(
            f"Contre {matchup['name']} ({matchup['losses']} défaite(s)), privilégiez : {counters}."
        )

    report.consistency = max(0, min(100, int(report.winrate)))
    return report
