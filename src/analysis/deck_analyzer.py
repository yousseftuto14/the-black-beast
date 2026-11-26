"""Audit du deck actuel : coût, rôles, niveaux et équilibre."""

from __future__ import annotations

from dataclasses import dataclass, field
from statistics import median
from typing import Any

from ..builder.knowledge_base import KB, KnowledgeBase
from ..models.schemas import OwnedCard, PlayerProfile


@dataclass
class DeckReport:
    """Diagnostic structuré d'un deck de 8 cartes."""

    avg_elixir: float = 0.0
    cost_curve: dict[str, int] = field(default_factory=dict)
    role_counts: dict[str, int] = field(default_factory=dict)
    win_conditions: list[str] = field(default_factory=list)
    spells: list[str] = field(default_factory=list)
    buildings: list[str] = field(default_factory=list)
    anti_air: list[str] = field(default_factory=list)
    attack: int = 0
    defense: int = 0
    balance: str = ""
    cycle: str = ""
    evolved: list[str] = field(default_factory=list)
    underleveled: list[dict[str, Any]] = field(default_factory=list)
    synergy_pairs: list[tuple[str, str]] = field(default_factory=list)
    strengths: list[str] = field(default_factory=list)
    weaknesses: list[str] = field(default_factory=list)
    recommendations: list[str] = field(default_factory=list)
    score: int = 0
    grade: str = "E"

    def to_dict(self) -> dict[str, Any]:
        return {
            "avgElixir": round(self.avg_elixir, 2),
            "costCurve": self.cost_curve,
            "roleCounts": self.role_counts,
            "winConditions": self.win_conditions,
            "spells": self.spells,
            "buildings": self.buildings,
            "antiAir": self.anti_air,
            "attack": self.attack,
            "defense": self.defense,
            "balance": self.balance,
            "cycle": self.cycle,
            "evolved": self.evolved,
            "underleveled": self.underleveled,
            "synergyPairs": [list(pair) for pair in self.synergy_pairs],
            "strengths": self.strengths,
            "weaknesses": self.weaknesses,
            "recommendations": self.recommendations,
            "score": self.score,
            "grade": self.grade,
        }


def _bucket(cost: int) -> str:
    if cost <= 2:
        return "1-2"
    if cost == 3:
        return "3"
    if cost == 4:
        return "4"
    return "5+"


def _grade(score: int) -> str:
    if score >= 90:
        return "A"
    if score >= 80:
        return "B"
    if score >= 70:
        return "C"
    if score >= 60:
        return "D"
    return "E"


def analyze_deck(
    deck: list[OwnedCard],
    profile: PlayerProfile | None = None,
    kb: KnowledgeBase = KB,
) -> DeckReport:
    """Analyse un deck et retourne un diagnostic structuré."""
    report = DeckReport()
    if not deck:
        report.weaknesses.append("Aucun deck actif disponible dans le profil.")
        return report

    costs = [kb.elixir(card.key) for card in deck]
    report.avg_elixir = sum(costs) / len(costs)

    for cost in costs:
        bucket = _bucket(cost)
        report.cost_curve[bucket] = report.cost_curve.get(bucket, 0) + 1
    report.cost_curve = dict(sorted(report.cost_curve.items(), key=lambda item: _bucket_order(item[0])))

    role_counts: dict[str, int] = {}
    for card in deck:
        for role in kb.get(card.key).roles:
            if role == "unknown":
                continue
            role_counts[role] = role_counts.get(role, 0) + 1
    report.role_counts = dict(sorted(role_counts.items(), key=lambda item: -item[1]))

    names = {card.key: card.name for card in deck}
    report.win_conditions = [names[c.key] for c in deck if kb.is_win_condition(c.key)]
    report.spells = [names[c.key] for c in deck if kb.is_spell(c.key)]
    report.buildings = [names[c.key] for c in deck if kb.is_building(c.key)]
    report.anti_air = [names[c.key] for c in deck if kb.has_air_defense(c.key)]
    report.evolved = [card.name for card in deck if card.is_evolved]

    # Équilibre attaque / défense et vitesse de cycle (spec §2).
    attack_roles = {"win_condition", "tank", "chip", "support"}
    defense_roles = {"defense", "building", "air_defense"}
    report.attack = sum(1 for card in deck if kb.get(card.key).roles & attack_roles)
    report.defense = sum(1 for card in deck if kb.get(card.key).roles & defense_roles)
    if report.attack > report.defense + 2:
        report.balance = "orienté attaque"
    elif report.defense > report.attack + 2:
        report.balance = "orienté défense"
    else:
        report.balance = "équilibré"
    cheap = sum(1 for cost in costs if cost <= 3)
    report.cycle = (
        "cycle rapide" if report.avg_elixir <= 3.3 or cheap >= 5
        else "cycle moyen" if report.avg_elixir <= 4.0
        else "cycle lent"
    )
    report.synergy_pairs = kb.synergy_pairs([card.key for card in deck])

    # Cartes sous-évoluées par rapport à leur niveau maximal et au reste du deck.
    # Comparaison en ratio (une légendaire 8/8 n'est pas sous-évoluée face à une commune 16/16).
    level_ratios = [card.level / max(card.max_level, 1) for card in deck]
    deck_median_ratio = median(level_ratios)
    for card in deck:
        # Le niveau maximal réellement atteignable dépend du roi (roi + 1).
        reachable = card.max_level
        if profile and profile.king_tower_level:
            reachable = min(reachable, profile.king_tower_level + 1)
        reasons: list[str] = []
        gap = reachable - card.level
        if gap >= 3:
            reasons.append(f"{gap} niveaux sous le maximum atteignable ({reachable})")
        if card.level / max(card.max_level, 1) < deck_median_ratio - 0.15:
            reasons.append("nettement derrière le niveau moyen du deck (rareté prise en compte)")
        if reasons:
            report.underleveled.append(
                {
                    "name": card.name,
                    "key": card.key,
                    "level": card.level,
                    "maxLevel": card.max_level,
                    "reachableLevel": reachable,
                    "reasons": reasons,
                }
            )

    # Forces
    if report.avg_elixir <= 3.3:
        report.strengths.append(f"Cycle rapide (moyenne {report.avg_elixir:.2f} élixir) : rotation efficace.")
    elif report.avg_elixir <= 4.0:
        report.strengths.append("Coût moyen équilibré, adapté à la plupart des matchups.")
    if len(report.win_conditions) == 1:
        report.strengths.append(f"Une seule condition de victoire ({report.win_conditions[0]}) : plan de jeu clair.")
    if len(report.anti_air) >= 2:
        report.strengths.append(f"Bonne couverture anti-air ({len(report.anti_air)} cartes).")
    if len(report.spells) >= 2:
        report.strengths.append("Deux sorts disponibles pour gérer les défenses adverses.")
    if len(report.synergy_pairs) >= 2:
        report.strengths.append(f"{len(report.synergy_pairs)} synergies fortes identifiées.")
    if report.evolved:
        report.strengths.append(f"Évolutions actives : {', '.join(report.evolved)}.")

    # Faiblesses + recommandations actionnables
    if not report.win_conditions:
        report.weaknesses.append("Aucune condition de victoire : le deck peine à finir les tours.")
        report.recommendations.append("Ajoutez une win condition (Hog Rider, Miner, Giant, Graveyard...).")
    elif len(report.win_conditions) > 2:
        report.weaknesses.append(f"{len(report.win_conditions)} win conditions : les pushes se dispersent.")
        report.recommendations.append("Réduisez à une ou deux win conditions et renforcez le soutien.")

    if report.avg_elixir >= 4.3:
        report.weaknesses.append(f"Coût moyen élevé ({report.avg_elixir:.2f}) : deck lent à tourner.")
        report.recommendations.append("Remplacez une carte coûteuse par une carte à 1-2 élixir pour accélérer le cycle.")
    elif report.avg_elixir < 2.3:
        report.weaknesses.append("Deck extrêmement léger : peu de puissance en un seul push.")
        report.recommendations.append("Ajoutez une carte de soutien à 4-5 élixir pour conclure les pushes.")

    if not report.spells:
        report.weaknesses.append("Aucun sort : difficile de nettoyer les groupes ou les bâtiments.")
        report.recommendations.append("Incluez au moins un sort (The Log, Fireball, Zap...).")
    elif len(report.spells) > 2:
        report.weaknesses.append("Trop de sorts : moins de présence sur le terrain.")
        report.recommendations.append("Remplacez un sort par une carte de défense.")

    if not report.anti_air:
        report.weaknesses.append("Aucune défense anti-air : vulnérable à Ballon / Lava Hound / Minions.")
        report.recommendations.append("Ajoutez Musketeer, Archers ou Bats.")

    if len(report.buildings) >= 3:
        report.weaknesses.append("Trop de bâtiments : deck passif et faible en mobilité.")
        report.recommendations.append("Conservez un maximum de deux bâtiments défensifs.")

    if report.underleveled:
        names_list = ", ".join(item["name"] for item in report.underleveled[:4])
        report.weaknesses.append(f"{len(report.underleveled)} carte(s) sous-évoluée(s) : {names_list}.")
        report.recommendations.append("Priorisez la montée de niveau des cartes sous-évoluées listées ci-dessus.")

    if profile and profile.king_tower_level and len(report.anti_air) < 2:
        report.recommendations.append(
            f"Avec un roi niveau {profile.king_tower_level}, renforcer l'anti-air stabilisera vos défenses."
        )

    # Score
    score = 100
    if not report.win_conditions:
        score -= 25
    elif len(report.win_conditions) > 2:
        score -= 15
    if report.avg_elixir >= 4.3:
        score -= min(25, int((report.avg_elixir - 4.3) * 20) + 5)
    elif report.avg_elixir < 2.3:
        score -= 8
    if not report.spells:
        score -= 15
    elif len(report.spells) > 2:
        score -= 6
    if not report.anti_air:
        score -= 12
    if len(report.buildings) >= 3:
        score -= 6
    score -= min(20, len(report.underleveled) * 4)
    score += min(8, len(report.synergy_pairs) * 2)
    report.score = max(0, min(100, score))
    report.grade = _grade(report.score)
    return report


def _bucket_order(bucket: str) -> int:
    return {"1-2": 0, "3": 1, "4": 2, "5+": 3}.get(bucket, 99)
