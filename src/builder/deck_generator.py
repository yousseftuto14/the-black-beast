"""Générateur de decks basé sur les cartes possédées et des règles de synergie.

Contraintes respectées : cartes verrouillées incluses, cartes exclues bannies,
une à deux win conditions, présence de sorts et d'anti-air, courbe d'élixir
raisonnable. Chaque deck produit est accompagné d'explications.
"""

from __future__ import annotations

import re
import zlib
from dataclasses import dataclass, field
from typing import Any, Iterable

from ..models.schemas import OwnedCard, to_key
from .knowledge_base import KB, KnowledgeBase

DECK_SIZE = 8

# Le deck doit récompenser le joueur, pas jouer tout seul (spec Master Class).
SKILL_NOTES: dict[str, str] = {
    "cycle": "Deck de cycle : il ne gagne pas tout seul. Vous devez défendre à bas coût, compter l'élixir adverse et relancer la win condition au bon moment.",
    "hog_cycle": "Hog Cycle : la carte est puissante mais prévisible. Votre niveau décide : timing, placement et lecture de la défense adverse font la différence.",
    "beatdown": "Beatdown : le tank ne suffit pas. Il faut choisir le bon moment pour poser, protéger le soutien et punir la lane adverse.",
    "golem_beatdown": "Golem : une seule erreur de timing coûte le match. Construisez derrière, économisez pour la contre-poussée et gérez les deux lanes.",
    "control": "Contrôle : vous gagnez en défendant mieux que l'adversaire. Chaque échange d'élixir et chaque placement comptent.",
    "siege": "Siège : la précision prime. Protégez le bâtiment, anticipez les contres et ne sur-engagez jamais.",
    "bridge_spam": "Bridge Spam : la pression est permanente, mais il faut décider quand pousser et quand défendre. La gestion d'élixir est tout.",
    "miner_chip": "Miner Chip : le Mineur est un outil de harcèlement, pas une victoire automatique. Choisissez la tour et le moment, et défendez ensuite.",
    "logbait": "Logbait : tout repose sur la gestion de La bûche adverse. Si vous placez vos appâts au bon moment, le Fût à gobelins passe.",
    "lava_air": "Lava / Air : le Molosse tank, mais c'est vous qui décidez du soutien et du moment de la deuxième vague.",
    "pekka_control": "P.E.K.K.A : excellente en défense, dangereuse en attaque. Votre lecture du terrain transforme la défense en victoire.",
}
ROLE_JUSTIFICATION: dict[str, str] = {
    "win_condition": "condition de victoire unique : elle finit la tour, tout le deck tourne autour d'elle",
    "support": "soutien à distance : élimine les défenses sans exposer la win condition",
    "air_defense": "couverture anti-air : nécessaire face à Ballon, Molosse et troupes volantes",
    "defense": "défense fiable : arrête les pushes adverses avec un avantage d'élixir",
    "splash": "dégâts de zone : nettoie les groupes et protège la win condition",
    "cycle": "carte de cycle : fait tourner le deck et garde la main active",
    "spell": "sort : dégage les défenses ou apporte la valeur nécessaire",
    "building": "bâtiment : fixe l'adversaire et protège la tour",
    "tank": "tank : encaisse pour laisser le soutien travailler",
    "chip": "chip damage : grappille des dégâts sans engagement total",
    "reset": "reset : annule l'inferno et les effets continus adverses",
    "sustain": "génération : garde un avantage d'élixir sur la durée",
    "bait": "appât : force l'adversaire à dépenser son sort",
}


@dataclass
class DeckSuggestion:
    """Deck proposé avec son explication."""

    name: str
    cards: list[OwnedCard]
    avg_elixir: float
    archetype: str
    score: int
    plan: str
    synergies: list[str]
    weaknesses: list[str]
    reasons: list[str]
    warnings: list[str] = field(default_factory=list)
    detailed_reasons: list[str] = field(default_factory=list)
    skill_note: str = ""
    role_breakdown: dict[str, int] = field(default_factory=dict)

    def keys(self) -> list[str]:
        return [card.key for card in self.cards]

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "cards": [card.to_dict() for card in self.cards],
            "avgElixir": round(self.avg_elixir, 2),
            "archetype": self.archetype,
            "score": self.score,
            "plan": self.plan,
            "synergies": self.synergies,
            "weaknesses": self.weaknesses,
            "reasons": self.reasons,
            "detailedReasons": self.detailed_reasons,
            "skillNote": self.skill_note,
            "roleBreakdown": self.role_breakdown,
            "warnings": self.warnings,
        }


class DeckGenerator:
    """Construit plusieurs decks cohérents à partir d'une collection."""

    def __init__(
        self,
        owned_cards: Iterable[OwnedCard],
        catalog: dict[str, dict[str, Any]] | None = None,
        kb: KnowledgeBase = KB,
    ) -> None:
        self.kb = kb
        self.catalog = catalog or {}
        self.pool: dict[str, OwnedCard] = {card.key: card for card in owned_cards}

    # ------------------------------------------------------------------ API
    def generate(
        self,
        locked: Iterable[str] = (),
        excluded: Iterable[str] = (),
        count: int = 3,
        strategy: str | None = None,
    ) -> list[DeckSuggestion]:
        """Génère ``count`` decks distincts.

        Args:
            locked: clés des cartes obligatoires.
            excluded: clés des cartes à ne jamais utiliser.
            count: nombre de decks à proposer.
            strategy: archétype cible (``cycle``, ``beatdown``, ``control``,
                ``siege``, ``bridge_spam``, ``miner_chip``...).
        """
        def base_key(value: str) -> str:
            return re.sub(r"_(evo|hero)$", "", to_key(value))

        locked_keys = [base_key(key) for key in locked if str(key).strip()]
        excluded_keys = {base_key(key) for key in excluded if str(key).strip()}
        warnings: list[str] = []

        pool = {key: card for key, card in self.pool.items() if key not in excluded_keys}
        locked_cards: list[OwnedCard] = []
        for key in locked_keys:
            if key in excluded_keys:
                warnings.append(f"« {key} » est à la fois verrouillée et exclue : exclusion prioritaire.")
            elif key not in pool:
                warnings.append(f"Carte verrouillée « {key} » non possédée : ignorée.")
            else:
                locked_cards.append(pool[key])

        if len(pool) < DECK_SIZE:
            raise ValueError(
                f"Il faut au moins {DECK_SIZE} cartes possédées pour générer un deck "
                f"(il n'en reste que {len(pool)} après exclusions)."
            )
        if strategy:
            strategy = to_key(strategy)
            if strategy not in self._known_archetypes():
                warnings.append(f"Archétype « {strategy} » inconnu : sélection libre.")

        ranked = sorted(pool.values(), key=lambda c: -self._rank(c, pool, strategy))
        ranked_wcs = [c for c in ranked if self.kb.is_win_condition(c.key)]
        primaries: list[OwnedCard] = []
        for card in [c for c in locked_cards if self.kb.is_win_condition(c.key)] + ranked_wcs + ranked:
            if card.key not in {p.key for p in primaries}:
                primaries.append(card)

        results: list[DeckSuggestion] = []
        seen: set[frozenset[str]] = set()
        index = 0
        max_attempts = max(count, 1) * 8
        while len(results) < max(1, count) and index < max_attempts:
            primary = primaries[index % len(primaries)]
            archetype = self._choose_archetype(primary, strategy, index)
            cards = self._build_deck(primary, pool, locked_cards, archetype, index)
            signature = frozenset(card.key for card in cards)
            if signature not in seen:
                seen.add(signature)
                results.append(self._describe(cards, archetype, primary, warnings, index))
            index += 1
        return results

    # -------------------------------------------------------------- internes
    def _known_archetypes(self) -> set[str]:
        return {
            archetype
            for card in self.pool.values()
            for archetype in self.kb.get(card.key).archetypes
        }

    def _rank(
        self,
        card: OwnedCard,
        pool: dict[str, OwnedCard],
        archetype: str | None,
    ) -> float:
        level_ratio = card.level / max(card.max_level, 1)
        synergy = sum(
            1
            for other in pool.values()
            if other.key != card.key
            and (
                card.key in self.kb.get(other.key).synergies
                or other.key in self.kb.get(card.key).synergies
            )
        )
        arch_bonus = 1 if archetype and archetype in self.kb.get(card.key).archetypes else 0
        noise = (zlib.crc32(card.key.encode("utf-8")) % 100) / 1000
        return level_ratio * 10 + min(synergy, 12) * 0.35 + arch_bonus * 2 + noise

    def _choose_archetype(self, primary: OwnedCard, strategy: str | None, variation: int) -> str:
        if strategy:
            return strategy
        archetypes = sorted(self.kb.get(primary.key).archetypes)
        return archetypes[variation % len(archetypes)] if archetypes else "control"

    def _build_deck(
        self,
        primary: OwnedCard,
        pool: dict[str, OwnedCard],
        locked: list[OwnedCard],
        archetype: str,
        variation: int,
    ) -> list[OwnedCard]:
        chosen: dict[str, OwnedCard] = {}

        def add(card: OwnedCard | None) -> bool:
            if card and card.key not in chosen and len(chosen) < DECK_SIZE:
                chosen[card.key] = card
                return True
            return False

        locked_keys = {card.key for card in locked}
        for card in locked:
            add(card)
        add(pool[primary.key])

        # Éventuelle seconde win condition (variation) sans jamais dépasser 2.
        if variation % 3 == 1 and len(chosen) < DECK_SIZE:
            other_wcs = sorted(
                (
                    card
                    for card in pool.values()
                    if self.kb.is_win_condition(card.key) and card.key not in chosen
                ),
                key=lambda c: -self._rank(c, pool, archetype),
            )
            if other_wcs and len(self._wcs(chosen)) < 2:
                add(other_wcs[0])

        # Sorts : un sort bon marché et un sort de valeur.
        spells = sorted(
            (card for card in pool.values() if self.kb.is_spell(card.key)),
            key=lambda c: (
                -(c.level / max(c.max_level, 1)),
                self.kb.elixir(c.key),
            ),
        )
        for group in (
            [c for c in spells if self.kb.elixir(c.key) <= 3],
            [c for c in spells if 4 <= self.kb.elixir(c.key) <= 6],
            [c for c in spells if self.kb.elixir(c.key) >= 7],
        ):
            if len(chosen) >= DECK_SIZE:
                break
            for card in group:
                if add(card):
                    break
        if not any(self.kb.is_spell(card.key) for card in chosen.values()) and spells:
            add(spells[0])

        # Remplissage pondéré (jamais plus de deux win conditions).
        roles = ["air_defense", "defense", "support", "splash", "cycle"]
        while len(chosen) < DECK_SIZE:
            at_capacity = len(self._wcs(chosen)) >= 2
            candidates = [
                (self._pick_score(card, chosen, archetype, variation, roles), card)
                for card in pool.values()
                if card.key not in chosen
                and not (at_capacity and self.kb.is_win_condition(card.key))
            ]
            if not candidates:
                break
            candidates.sort(key=lambda item: (-item[0], item[1].key))
            best = candidates[0][1]
            if not self._has_role(chosen, "air_defense"):
                air = [
                    card
                    for card in pool.values()
                    if card.key not in chosen and self.kb.has_air_defense(card.key)
                ]
                if air:
                    best = max(
                        air,
                        key=lambda c: self._pick_score(c, chosen, archetype, variation, roles),
                    )
            add(best)

        # Ajustements finaux : anti-air puis courbe d'élixir.
        self._ensure_air(chosen, pool, locked_keys)
        self._force_role(chosen, pool, locked_keys,
                         lambda c: self.kb.has_air_defense(c.key),
                         lambda c: self.kb.has_air_defense(c.key), 2)
        self._force_role(chosen, pool, locked_keys,
                         lambda c: self.kb.is_spell(c.key) and self.kb.elixir(c.key) <= 3,
                         lambda c: self.kb.is_spell(c.key) and self.kb.elixir(c.key) <= 3, 1)
        self._force_role(chosen, pool, locked_keys,
                         lambda c: self.kb.is_spell(c.key) and self.kb.elixir(c.key) >= 4,
                         lambda c: self.kb.is_spell(c.key) and self.kb.elixir(c.key) >= 4, 1)
        self._force_role(chosen, pool, locked_keys,
                         lambda c: self.kb.elixir(c.key) <= 2,
                         lambda c: self.kb.elixir(c.key) <= 2, 2)
        self._smooth_curve(chosen, pool, locked_keys)
        return list(chosen.values())

    def _wcs(self, chosen: dict[str, OwnedCard]) -> list[OwnedCard]:
        return [card for card in chosen.values() if self.kb.is_win_condition(card.key)]

    def _has_role(self, chosen: dict[str, OwnedCard], role: str) -> bool:
        return any(role in self.kb.get(card.key).roles for card in chosen.values())

    def _pick_score(
        self,
        card: OwnedCard,
        chosen: dict[str, OwnedCard],
        archetype: str,
        variation: int,
        roles: list[str],
    ) -> float:
        meta = self.kb.get(card.key)
        level_ratio = card.level / max(card.max_level, 1)
        synergy = sum(
            1
            for other in chosen.values()
            if card.key in self.kb.get(other.key).synergies
            or other.key in meta.synergies
        )
        score = level_ratio * 30 + synergy * 6
        for role in roles:
            if role in meta.roles:
                score += 10 if not self._has_role(chosen, role) else 2
        if archetype in meta.archetypes:
            score += 6
        avg = sum(self.kb.elixir(c.key) for c in chosen.values()) / max(1, len(chosen))
        cost = self.kb.elixir(card.key)
        if avg > 3.6 and cost <= 2:
            score += 4
        if avg < 2.6 and cost >= 5:
            score += 3
        if self.kb.is_building(card.key) and self._has_role(chosen, "building"):
            score -= 5
        if self.kb.is_spell(card.key) and sum(
            1 for c in chosen.values() if self.kb.is_spell(c.key)
        ) >= 2:
            score -= 10
        score += (zlib.crc32(f"{card.key}:{variation}".encode("utf-8")) % 9) / 2
        return score

    def _replace_weakest(
        self,
        chosen: dict[str, OwnedCard],
        replacement: OwnedCard,
        locked_keys: set[str],
    ) -> None:
        candidates = [
            card
            for card in chosen.values()
            if card.key not in locked_keys and not self.kb.is_win_condition(card.key)
        ]
        if not candidates:
            return
        weakest = min(
            candidates,
            key=lambda c: (
                c.level / max(c.max_level, 1),
                self.kb.elixir(c.key),
                c.key,
            ),
        )
        del chosen[weakest.key]
        chosen[replacement.key] = replacement

    def _ensure_air(
        self,
        chosen: dict[str, OwnedCard],
        pool: dict[str, OwnedCard],
        locked_keys: set[str],
    ) -> None:
        if self._has_role(chosen, "air_defense") or len(chosen) >= DECK_SIZE:
            return
        air = [
            card
            for card in pool.values()
            if card.key not in chosen and self.kb.has_air_defense(card.key)
        ]
        if air:
            best = max(air, key=lambda c: c.level / max(c.max_level, 1))
            self._replace_weakest(chosen, best, locked_keys)

    def _force_role(
        self,
        chosen: dict[str, OwnedCard],
        pool: dict[str, OwnedCard],
        locked_keys: set[str],
        current_test,
        candidate_test,
        minimum: int,
    ) -> None:
        """Remplace la carte la plus faible pour atteindre un quota de rôle."""
        if sum(1 for card in chosen.values() if current_test(card)) >= minimum:
            return
        candidates = [
            card for card in pool.values()
            if card.key not in chosen and candidate_test(card)
        ]
        if not candidates:
            return
        best = max(candidates, key=lambda c: (c.level / max(c.max_level, 1), -self.kb.elixir(c.key)))
        removable = [
            card for card in chosen.values()
            if card.key not in locked_keys
            and not self.kb.is_win_condition(card.key)
            and not (self.kb.is_spell(card.key) and current_test(card))
        ]
        if not removable:
            return
        weakest = min(removable, key=lambda c: (c.level / max(c.max_level, 1), self.kb.elixir(c.key)))
        del chosen[weakest.key]
        chosen[best.key] = best

    def _smooth_curve(
        self,
        chosen: dict[str, OwnedCard],
        pool: dict[str, OwnedCard],
        locked_keys: set[str],
    ) -> None:
        if len(chosen) != DECK_SIZE:
            return
        avg = sum(self.kb.elixir(c.key) for c in chosen.values()) / DECK_SIZE
        if avg <= 4.2:
            return
        expensive = [
            card
            for card in chosen.values()
            if card.key not in locked_keys
            and not self.kb.is_win_condition(card.key)
            and self.kb.elixir(card.key) >= 5
        ]
        cheap = [
            card
            for card in pool.values()
            if card.key not in chosen
            and self.kb.elixir(card.key) <= 3
            and not self.kb.is_spell(card.key)
        ]
        if expensive and cheap:
            drop = min(expensive, key=lambda c: c.level / max(c.max_level, 1))
            best = max(cheap, key=lambda c: c.level / max(c.max_level, 1))
            del chosen[drop.key]
            chosen[best.key] = best

    # ------------------------------------------------------------- scored av
    def _score(self, cards: list[OwnedCard]) -> int:
        keys = [card.key for card in cards]
        avg = sum(self.kb.elixir(key) for key in keys) / len(keys)
        levels = sum(card.level / max(card.max_level, 1) for card in cards) / len(cards)
        wcs = sum(1 for key in keys if self.kb.is_win_condition(key))
        spells = sum(1 for key in keys if self.kb.is_spell(key))
        air = sum(1 for key in keys if self.kb.has_air_defense(key))
        cycle = sum(1 for key in keys if self.kb.elixir(key) <= 2)

        score = levels * 35 + min(10, self.kb.synergy_score(keys) * 3)
        score += 15 if wcs == 1 else 8 if wcs == 2 else -25
        score += 10 if spells == 2 else 5 if spells == 1 else -15 if spells == 0 else -5
        score += 8 if air >= 1 else -12
        score += 4 if cycle >= 1 else -3
        if 2.6 <= avg <= 4.0:
            score += 10
        elif 4.0 < avg <= 4.5:
            score += 4
        else:
            score -= 6
        roles = set()
        for key in keys:
            roles.update(self.kb.get(key).roles)
        roles.discard("unknown")
        score += min(8, len(roles))
        return max(0, min(100, round(score)))

    def _plan(self, archetype: str, primary: OwnedCard, cards: list[OwnedCard]) -> str:
        support = [
            card.name
            for card in cards
            if not self.kb.is_win_condition(card.key) and not self.kb.is_spell(card.key)
        ][:3]
        spells = [card.name for card in cards if self.kb.is_spell(card.key)]
        support_txt = ", ".join(support) or "vos cartes de soutien"
        spell_txt = ", ".join(spells) or "vos sorts"

        if archetype in {"beatdown", "golem_beatdown", "lava_air"}:
            return (
                f"Montez un push derrière {primary.name} avec {support_txt}. "
                f"Utilisez {spell_txt} pour détruire les défenses adverses, puis appuyez pour la tour."
            )
        if archetype in {"cycle", "hog_cycle"}:
            return (
                f"Défendez à bas coût avec {support_txt}, puis relancez {primary.name} dès que le cycle le permet. "
                f"{spell_txt} gèrent les réponses adverses."
            )
        if archetype == "siege":
            return (
                f"Protégez votre bâtiment de siège avec {support_txt} et {spell_txt}. "
                "Une fois la tour verrouillée, défendez sans sur-engager."
            )
        if archetype == "miner_chip":
            return (
                f"Envoyez {primary.name} en harcèlement régulier, défendez avec {support_txt} "
                f"et maximisez la valeur de {spell_txt}."
            )
        if archetype == "bridge_spam":
            return (
                f"Exercez une pression constante sur le pont avec {primary.name} et {support_txt}; "
                f"forcez l'adversaire à dépenser, puis concludez avec {spell_txt}."
            )
        return (
            f"Défendez activement avec {support_txt}, punissez les sur-dépenses adverses avec "
            f"{primary.name} et gardez {spell_txt} pour la fin."
        )

    def _describe(
        self,
        cards: list[OwnedCard],
        archetype: str,
        primary: OwnedCard,
        warnings: list[str],
        variation: int,
    ) -> DeckSuggestion:
        keys = [card.key for card in cards]
        names = {card.key: card.name for card in cards}
        avg = sum(self.kb.elixir(key) for key in keys) / len(keys)

        pairs = self.kb.synergy_pairs(keys)
        synergies = [f"{names[a]} + {names[b]}" for a, b in pairs[:4]]

        # On met en avant les menaces offensives (win conditions adverses) ;
        # les sorts bon marché sont écartés car peu pertinents comme faiblesse.
        all_threats = [key for key in self.kb.weaknesses_for(keys) if key not in names]
        priority = [key for key in all_threats if self.kb.is_win_condition(key)]
        secondary = sorted(
            key
            for key in all_threats
            if not self.kb.is_win_condition(key)
            and key not in {"arrows", "zap", "the_log", "ice_spirit", "fire_spirit"}
        )
        threats = priority + secondary
        weaknesses: list[str] = []
        for key in threats[:4]:
            label = self.catalog.get(key, {}).get("name", key.replace("_", " ").title())
            weaknesses.append(f"Vulnérable à {label}.")
        if not weaknesses:
            weaknesses.append("Aucune faiblesse majeure identifiée par les règles.")

        reasons = [
            f"Niveau moyen des cartes : {sum(c.level for c in cards) / len(cards):.1f}.",
            f"Courbe à {avg:.2f} élixir en moyenne.",
            f"{len(pairs)} synergie(s) détectée(s).",
        ]
        if any(card.is_evolved for card in cards):
            evolved = ", ".join(card.name for card in cards if card.is_evolved)
            reasons.append(f"Évolutions disponibles : {evolved}.")

        # Justification cartes par cartes : pourquoi chacune est là.
        detailed: list[str] = []
        for card in sorted(cards, key=lambda c: self.kb.elixir(c.key)):
            roles = sorted(self.kb.get(card.key).roles)
            primary_role = roles[0] if roles else "soutien"
            why = ROLE_JUSTIFICATION.get(primary_role, "complète la courbe et les rôles du deck")
            detailed.append(
                f"{card.name} ({self.kb.elixir(card.key)} el, {primary_role}) — {why}."
            )
        breakdown: dict[str, int] = {}
        for card in cards:
            for role in self.kb.get(card.key).roles:
                breakdown[role] = breakdown.get(role, 0) + 1

        return DeckSuggestion(
            name=f"{self.kb.archetype_label(archetype)} · {primary.name}",
            cards=cards,
            avg_elixir=avg,
            archetype=archetype,
            score=self._score(cards),
            plan=self._plan(archetype, primary, cards),
            synergies=synergies or ["Aucune synergie explicite détectée."],
            weaknesses=weaknesses,
            reasons=reasons,
            warnings=list(warnings),
            detailed_reasons=detailed,
            skill_note=SKILL_NOTES.get(archetype, "Ce deck demande de la lecture de match et une bonne gestion de l'élixir."),
            role_breakdown=dict(sorted(breakdown.items())),
        )
