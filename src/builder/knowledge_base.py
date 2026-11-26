"""Base de connaissances heuristique sur les cartes.

C'est le « moteur IA » du projet : un système de règles explicites
(rôles, archétypes, synergies, faiblesses) qui rend les recommandations
explicables. Ce n'est pas un modèle appris, mais les décisions sont
traçables et faciles à enrichir.

Format de chaque ligne :
    (clé, élixir, rôles, archétypes, synergies, faiblesses)
Les listes sont séparées par des virgules.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable

from ..models.schemas import to_key

ROLE_LABELS: dict[str, str] = {
    "win_condition": "condition de victoire",
    "tank": "tank",
    "support": "soutien",
    "splash": "dégâts de zone",
    "air_defense": "anti-air",
    "flying": "volante",
    "defense": "défense",
    "cycle": "cycle rapide",
    "spell": "sort",
    "building": "bâtiment",
    "swarm": "groupe",
    "bait": "appât",
    "heavy": "lourd",
    "chip": "chip damage",
    "reset": "reset (inferno)",
    "sustain": "génération d'élixir",
    "ranged": "à distance",
    "spawn": "invocation",
    "control": "contrôle",
    "siege": "siège",
    "charge": "charge",
}

# (clé, élixir, rôles, archétypes, synergies, faiblesses)
_CARD_TABLE: list[tuple[str, int, str, str, str, str]] = [
    ("hog_rider", 4, "win_condition,cycle", "hog_cycle,cycle", "ice_golem,ice_spirit,cannon,musketeer,skeletons,fireball,the_log", "skeleton_army,barbarians,pekka,inferno_tower,bomb_tower,tornado"),
    ("giant", 5, "win_condition,tank,heavy", "beatdown", "musketeer,baby_dragon,witch,elixir_collector,lightning", "pekka,inferno_tower,skeleton_army,bats,rocket"),
    ("golem", 8, "win_condition,tank,heavy", "golem_beatdown,beatdown", "baby_dragon,lightning,elixir_collector,tornado,mega_minion", "inferno_tower,pekka,rocket,graveyard,bats"),
    ("lava_hound", 7, "win_condition,tank,flying", "lava_air,air", "balloon,baby_dragon,mega_minion,lightning,arrows", "musketeer,inferno_tower,archers,wizard,tesla"),
    ("balloon", 5, "win_condition,flying,heavy", "lava_air,beatdown", "lava_hound,baby_dragon,freeze,rage", "musketeer,inferno_tower,archers,wizard,bats"),
    ("mortar", 4, "win_condition,building,defense,siege", "siege,control", "tornado,knight,bats,ice_spirit,archers", "giant,hog_rider,rocket,x_bow,lava_hound"),
    ("x_bow", 6, "win_condition,building,defense,siege", "siege,control", "tesla,knight,archers,ice_spirit,skeletons", "giant,rocket,hog_rider,lava_hound,battle_ram"),
    ("royal_giant", 6, "win_condition,tank,heavy", "beatdown,control", "fisherman,lightning,musketeer,barbarian_hut", "pekka,inferno_tower,bats,skeleton_army,rocket"),
    ("battle_ram", 3, "win_condition,cycle", "bridge_spam,cycle", "bandit,musketeer,barbarians,fireball", "pekka,barbarians,skeleton_army,valkyrie,cannon"),
    ("ram_rider", 5, "win_condition,cycle", "cycle,beatdown", "bandit,musketeer,ice_golem,fireball", "pekka,barbarians,inferno_tower,skeleton_army"),
    ("miner", 3, "win_condition,chip,cycle", "miner_chip,control", "poison,bats,goblin_gang,wall_breakers,swarm", "barbarians,valkyrie,knight,minion_horde"),
    ("graveyard", 5, "win_condition,spell,chip", "miner_chip,control", "giant,pekka,ice_golem,poison,tornado,freeze", "valkyrie,wizard,archers,baby_dragon"),
    ("pekka", 7, "win_condition,tank,heavy,defense", "pekka_control,beatdown,control", "battle_ram,bandit,lightning,musketeer,executioner", "skeleton_army,bats,inferno_tower,goblin_gang"),
    ("sparky", 6, "win_condition,heavy,defense,splash", "beatdown", "pekka,giant,freeze,lightning,elixir_collector", "zap,lightning,barbarians,skeleton_army"),
    ("prince", 5, "win_condition,heavy,charge", "beatdown,bridge_spam", "dark_prince,giant,valkyrie,lightning", "skeleton_army,barbarians,valkyrie,inferno_tower"),
    ("dark_prince", 4, "win_condition,splash,charge", "beatdown,bridge_spam", "prince,battle_ram,bandit", "valkyrie,barbarians,skeleton_army,knight"),
    ("giant_skeleton", 5, "win_condition,heavy,splash", "beatdown,control", "freeze,lightning,giant", "bats,minions,minion_horde,rocket"),
    ("wall_breakers", 2, "win_condition,cycle,swarm", "cycle,miner_chip", "miner,bats,goblin_gang,fireball", "the_log,arrows,valkyrie,bomb_tower"),
    ("royal_hogs", 4, "win_condition,swarm", "bridge_spam,cycle", "heal,fireball,musketeer,ice_golem", "fireball,poison,valkyrie,bomb_tower,rocket"),
    ("musketeer", 4, "support,air_defense,defense,ranged", "control,cycle,hog_cycle", "hog_rider,miner,giant,tornado", "fireball,lightning,rocket,poison"),
    ("witch", 5, "support,splash,air_defense", "beatdown,control", "giant,golem,pekka,tombstone", "fireball,poison,lightning,valkyrie"),
    ("wizard", 5, "support,splash,air_defense", "beatdown,control", "giant,golem,pekka", "fireball,lightning,poison,rocket"),
    ("baby_dragon", 4, "support,splash,flying,air_defense", "beatdown,lava_air,control", "golem,lava_hound,balloon,giant", "fireball,lightning,musketeer"),
    ("executioner", 5, "support,splash,air_defense", "control,beatdown", "tornado,golem,giant,pekka", "fireball,lightning,rocket"),
    ("archers", 3, "support,air_defense,ranged,defense", "cycle,control,logbait", "hog_rider,miner,x_bow,mortar", "fireball,arrows,the_log,valkyrie"),
    ("spear_goblins", 2, "cycle,air_defense,ranged,swarm", "cycle,bait", "hog_rider,miner,prince", "arrows,the_log,fireball,bats"),
    ("dart_goblin", 3, "support,air_defense,ranged", "cycle,control", "hog_rider,miner,x_bow", "fireball,the_log,arrows,prince"),
    ("flying_machine", 4, "support,air_defense,ranged,flying", "cycle,control", "hog_rider,miner,mortar", "fireball,lightning,archers,wizard"),
    ("mega_minion", 3, "support,air_defense,flying,defense", "control,cycle,lava_air", "golem,lava_hound,balloon,giant", "fireball,arrows,musketeer,wizard"),
    ("minion_horde", 5, "swarm,flying,air_defense", "air,swarm", "lava_hound,balloon,giant", "arrows,fireball,poison,wizard"),
    ("minions", 3, "swarm,flying,air_defense", "cycle,air", "balloon,lava_hound,hog_rider", "arrows,fireball,zap,musketeer"),
    ("bats", 2, "swarm,flying,air_defense,cycle", "cycle,bait", "hog_rider,miner,ram_rider,balloon", "arrows,fireball,zap,the_log,valkyrie"),
    ("goblin_gang", 3, "swarm,air_defense,cycle,bait", "logbait,cycle", "miner,hog_rider,prince", "the_log,arrows,valkyrie,fireball"),
    ("skeleton_army", 3, "swarm,defense", "control,cycle", "hog_rider,miner,golem", "the_log,arrows,fireball,valkyrie,baby_dragon"),
    ("electro_wizard", 4, "support,air_defense,reset,splash", "control,beatdown", "giant,golem,balloon,pekka", "fireball,lightning,poison,rocket"),
    ("ice_wizard", 3, "support,air_defense,splash", "control,cycle", "giant,hog_rider,miner,golem", "fireball,lightning,poison"),
    ("firecracker", 3, "support,air_defense,splash,ranged", "cycle,control", "hog_rider,miner,mortar", "fireball,lightning,prince"),
    ("royal_recruits", 7, "swarm,defense,heavy", "control,beatdown", "wall_breakers,balloon,hog_rider", "fireball,poison,rocket,valkyrie"),
    ("mega_knight", 7, "tank,splash,heavy,defense", "beatdown,control", "bats,goblin_gang,skeletons,minions", "inferno_tower,pekka,musketeer,rocket"),
    ("bandit", 3, "defense,cycle", "bridge_spam,cycle,control", "battle_ram,ram_rider,pekka,hog_rider", "barbarians,skeleton_army,valkyrie,knight"),
    ("fisherman", 3, "defense,cycle,reset", "control,cycle,beatdown", "royal_giant,hog_rider,giant,golem", "fireball,lightning,poison"),
    ("elite_barbarians", 4, "swarm,heavy,defense", "bridge_spam,cycle", "hog_rider,miner", "fireball,poison,valkyrie,bomb_tower,rocket"),
    ("barbarians", 5, "swarm,defense", "control,beatdown", "hog_rider,golem,giant", "fireball,poison,valkyrie,rocket,lightning"),
    ("valkyrie", 4, "defense,splash,swarm", "control,beatdown", "graveyard,miner,hog_rider,golem", "fireball,lightning,rocket,pekka"),
    ("knight", 3, "defense,cycle,tank", "cycle,control", "hog_rider,miner,mortar,x_bow", "fireball,lightning,poison,rocket"),
    ("ice_golem", 2, "cycle,tank,defense", "hog_cycle,cycle", "hog_rider,musketeer,cannon,fireball", "inferno_tower,pekka,rocket"),
    ("lumberjack", 4, "defense,cycle", "beatdown,cycle", "golem,balloon,giant,pekka", "fireball,lightning,poison,barbarians"),
    ("guards", 3, "defense,swarm,cycle", "control,cycle", "hog_rider,miner,pekka", "fireball,arrows,the_log,valkyrie"),
    ("goblins", 2, "swarm,cycle", "cycle,bait", "hog_rider,miner", "arrows,the_log,zap,valkyrie"),
    ("skeletons", 1, "swarm,cycle", "hog_cycle,cycle", "hog_rider,cannon,ice_spirit", "the_log,arrows,zap,valkyrie"),
    ("ice_spirit", 1, "cycle,defense,reset", "hog_cycle,cycle", "hog_rider,musketeer,cannon", "fireball,the_log"),
    ("fire_spirit", 1, "cycle,splash", "cycle,bait", "hog_rider,miner", "arrows,zap,the_log"),
    ("cannon", 3, "building,defense", "hog_cycle,control,cycle", "hog_rider,musketeer,ice_spirit", "giant,fireball,rocket,hog_rider"),
    ("tesla", 4, "building,defense,air_defense", "control,siege", "x_bow,mortar,hog_rider", "giant,fireball,lightning,rocket"),
    ("bomb_tower", 5, "building,defense,splash", "control", "hog_rider,golem,giant", "giant,fireball,lightning,rocket"),
    ("inferno_tower", 5, "building,defense", "control", "golem,giant,pekka,lava_hound,balloon", "lightning,fireball,rocket,hog_rider"),
    ("tombstone", 3, "building,defense,swarm", "control,cycle", "pekka,hog_rider,golem,giant", "fireball,poison,rocket,lightning"),
    ("goblin_cage", 4, "building,defense", "control,cycle", "hog_rider,miner,pekka", "fireball,lightning,rocket"),
    ("goblin_hut", 5, "building,spawn,swarm", "control,beatdown", "giant,golem,pekka", "fireball,poison,rocket,lightning"),
    ("barbarian_hut", 5, "building,spawn,swarm", "control,beatdown", "giant,golem,royal_giant", "fireball,poison,rocket,lightning"),
    ("furnace", 4, "building,spawn,splash", "control,beatdown", "giant,golem,pekka,miner", "fireball,poison,rocket,lightning"),
    ("elixir_collector", 6, "building,sustain", "beatdown", "golem,giant,pekka,sparky", "miner,rocket,lightning,fireball"),
    ("fireball", 4, "spell,splash", "cycle,control", "musketeer,archers,witch,wizard", ""),
    ("zap", 2, "spell,reset", "cycle,control", "balloon,sparky,inferno_tower,prince", ""),
    ("arrows", 3, "spell,splash", "cycle,bait", "minion_horde,bats,swarm", ""),
    ("the_log", 2, "spell", "cycle,logbait", "goblin_gang,skeleton_army,bats,goblins", ""),
    ("lightning", 6, "spell,heavy", "beatdown,control", "golem,sparky,inferno_tower,musketeer,witch", ""),
    ("rocket", 6, "spell,heavy", "control,siege", "x_bow,mortar,witch,inferno_tower,elixir_collector", ""),
    ("poison", 4, "spell,splash", "miner_chip,control", "miner,graveyard,goblin_hut,barbarian_hut,musketeer", ""),
    ("freeze", 4, "spell", "beatdown,control", "balloon,graveyard,golem,sparky", ""),
    ("earthquake", 3, "spell,building", "control,siege", "x_bow,mortar,goblin_hut,barbarian_hut,furnace", ""),
    ("rage", 3, "spell,support", "beatdown", "golem,balloon,pekka,wall_breakers", ""),
    ("heal", 3, "spell,sustain", "beatdown,bridge_spam", "royal_hogs,balloon,golem", ""),
    ("mirror", 3, "spell,support", "cycle,control", "hog_rider,graveyard,prince", ""),
    ("clone", 3, "spell,support", "beatdown", "golem,balloon,pekka,graveyard", ""),
    ("tornado", 3, "spell,control", "control", "executioner,golem,balloon", ""),
    ("giant_snowball", 3, "spell,control", "cycle,control", "hog_rider,musketeer", ""),
    ("void", 4, "spell,splash", "control,beatdown", "graveyard,golem,swarm", ""),
    # --- Cartes récentes (catalogue officiel 2026) ---
    ("archer_queen", 4, "support,ranged,air_defense,defense", "control,cycle", "little_prince,royal_ghost", "fireball,lightning,rocket"),
    ("barbarian_barrel", 3, "win_condition,cycle,swarm", "cycle,bridge_spam", "royal_ghost,miner", "the_log,valkyrie,bomb_tower"),
    ("battle_healer", 4, "support,sustain", "beatdown,control", "golem,giant,pekka", "fireball,lightning,poison"),
    ("berserker", 3, "defense,splash,swarm", "cycle,control", "hog_rider,miner", "fireball,valkyrie,baby_dragon"),
    ("bomber", 3, "splash,swarm", "cycle,control", "miner,hog_rider", "fireball,arrows,valkyrie"),
    ("boss_bandit", 4, "defense,cycle", "bridge_spam,control", "battle_ram,pekka", "barbarians,valkyrie,skeleton_army"),
    ("bowler", 5, "splash,defense,ranged", "control,beatdown", "tornado,graveyard,golem", "fireball,lightning,rocket"),
    ("cannon_cart", 4, "win_condition,building,defense", "siege,control", "royal_hogs,ice_golem", "giant,hog_rider,rocket"),
    ("electro_dragon", 5, "air_defense,splash,flying", "control,beatdown", "lava_hound,balloon,golem", "fireball,lightning,musketeer"),
    ("electro_giant", 7, "win_condition,tank,heavy,reset", "beatdown", "lightning,heal,freeze", "inferno_tower,pekka,rocket,bats"),
    ("electro_spirit", 1, "cycle,reset,splash", "cycle,hog_cycle", "hog_rider,balloon,sparky", "the_log,fireball"),
    ("elixir_golem", 3, "tank,cycle", "beatdown,cycle", "golem,giant,lumberjack", "inferno_tower,pekka,rocket"),
    ("goblin_barrel", 3, "win_condition,chip,swarm,bait", "logbait,cycle", "princess,goblin_gang,skeleton_army,ice_spirit,rascals", "the_log,arrows,baby_dragon,valkyrie"),
    ("goblin_curse", 3, "spell,chip", "control,cycle", "miner,graveyard", ""),
    ("goblin_demolisher", 5, "support,ranged,defense", "control,beatdown", "giant,golem,pekka", "fireball,lightning,prince"),
    ("goblin_drill", 4, "win_condition,building,cycle", "cycle,control", "miner,poison,bats", "fireball,rocket,earthquake,hog_rider"),
    ("goblin_giant", 6, "tank,heavy", "beatdown", "goblin_barrel,princess,skeleton_barrel", "fireball,poison,valkyrie,inferno_tower"),
    ("goblin_machine", 4, "support,ranged,swarm", "control,cycle", "miner,hog_rider", "fireball,lightning,arrows"),
    ("goblinstein", 7, "tank,support,defense", "beatdown,control", "goblin_giant,little_prince", "fireball,lightning,rocket"),
    ("golden_knight", 6, "win_condition,heavy,charge", "beatdown,bridge_spam", "royal_recruits,lightning", "skeleton_army,bats,inferno_tower"),
    ("heal_spirit", 2, "cycle,sustain", "cycle,beatdown", "golem,balloon,royal_hogs", "fireball,the_log,zap"),
    ("hunter", 4, "defense,ranged,splash", "control,beatdown", "balloon,lava_hound,hog_rider", "fireball,lightning,prince"),
    ("inferno_dragon", 4, "air_defense,splash,flying", "control,beatdown", "golem,giant,lava_hound", "fireball,lightning,musketeer"),
    ("little_prince", 3, "support,ranged,defense", "control,cycle", "archer_queen,royal_ghost,goblin_barrel", "fireball,lightning,rocket"),
    ("magic_archer", 5, "support,splash,ranged", "control,beatdown", "giant,golem,tornado", "fireball,lightning,poison"),
    ("mighty_miner", 4, "win_condition,tank,cycle", "miner_chip,control", "poison,bats,goblin_barrel", "barbarians,valkyrie,pekka"),
    ("mini_p_e_k_k_a", 4, "defense,heavy", "control,beatdown", "hog_rider,miner,giant", "skeleton_army,bats"),
    ("minion_giant", 5, "flying,tank", "beatdown,air", "lava_hound,balloon,baby_dragon", "musketeer,inferno_tower,archers"),
    ("monk", 5, "defense,tank,reset", "control,beatdown", "giant,golem,balloon", "fireball,lightning,poison"),
    ("mother_witch", 4, "support,splash,defense", "control,beatdown", "golem,giant,pekka", "fireball,lightning,rocket"),
    ("night_witch", 3, "support,swarm,splash", "cycle,control", "miner,hog_rider", "fireball,arrows,valkyrie"),
    ("p_e_k_k_a", 7, "win_condition,tank,heavy,defense", "pekka_control,beatdown,control", "battle_ram,bandit,lightning,musketeer", "skeleton_army,bats,inferno_tower"),
    ("phoenix", 3, "flying,defense,sustain", "cycle,control", "lava_hound,balloon,hog_rider", "arrows,fireball,musketeer"),
    ("princess", 3, "support,ranged,splash,bait", "logbait,cycle,control", "goblin_barrel,goblin_gang,skeleton_army", "the_log,arrows,fireball"),
    ("rascals", 5, "swarm,defense", "control,beatdown", "miner,hog_rider,golem", "fireball,valkyrie,poison,baby_dragon"),
    ("ronin", 3, "defense,cycle", "cycle,control", "hog_rider,miner", "barbarians,valkyrie,skeleton_army"),
    ("royal_delivery", 3, "spell,swarm,support", "cycle,control", "miner,hog_rider,goblin_barrel", "fireball,arrows,valkyrie"),
    ("royal_ghost", 3, "defense,cycle", "control,cycle", "archer_queen,battle_healer,goblin_barrel", "fireball,lightning,valkyrie"),
    ("rune_giant", 7, "win_condition,tank,heavy,reset", "beatdown,control", "freeze,lightning,battle_healer", "inferno_tower,pekka,rocket,skeleton_army"),
    ("skeleton_barrel", 2, "win_condition,swarm,cycle", "cycle,bait", "miner,bats,goblin_barrel", "the_log,arrows,valkyrie"),
    ("skeleton_dragons", 5, "flying,swarm", "air,beatdown", "lava_hound,balloon", "arrows,fireball,wizard"),
    ("skeleton_king", 7, "win_condition,tank,heavy", "beatdown", "skeleton_barrel,bats,freeze", "inferno_tower,pekka,rocket,fireball"),
    ("spirit_empress", 4, "support,flying,air_defense,sustain", "control,beatdown", "lava_hound,golem,balloon", "fireball,lightning,musketeer"),
    ("suspicious_bush", 3, "swarm,bait,defense", "bait,cycle", "goblin_barrel,miner", "the_log,arrows,fireball"),
    ("three_musketeers", 9, "support,ranged,air_defense,heavy", "beatdown,control", "golem,giant,tornado", "fireball,lightning,rocket,poison"),
    ("vines", 4, "spell,control", "control,cycle", "goblin_barrel,miner,hog_rider", ""),
    ("zappies", 4, "defense,ranged,reset", "control,cycle", "hog_rider,miner,giant", "fireball,lightning,prince"),
]

_ARCHETYPE_LABELS: dict[str, str] = {
    "beatdown": "Beatdown (tank + soutien)",
    "cycle": "Cycle rapide",
    "control": "Contrôle",
    "bait": "Appât",
    "logbait": "Logbait",
    "siege": "Siège",
    "bridge_spam": "Bridge spam",
    "hog_cycle": "Hog cycle",
    "golem_beatdown": "Golem beatdown",
    "lava_air": "Lava / air",
    "miner_chip": "Miner chip",
    "pekka_control": "PEKKA contrôle",
    "air": "Air",
    "swarm": "Groupes",
}


@dataclass(frozen=True)
class CardMeta:
    """Métadonnées d'une carte."""

    key: str
    elixir: int
    roles: frozenset[str]
    archetypes: frozenset[str]
    synergies: tuple[str, ...]
    weak_to: tuple[str, ...]

    def labels(self) -> list[str]:
        return [ROLE_LABELS.get(role, role) for role in sorted(self.roles)]


class KnowledgeBase:
    """Interrogation de la table de règles."""

    def __init__(self, table: Iterable[tuple[str, int, str, str, str, str]] = _CARD_TABLE) -> None:
        self._cards: dict[str, CardMeta] = {}
        for key, elixir, roles, archetypes, synergies, weak_to in table:
            self._cards[to_key(key)] = CardMeta(
                key=to_key(key),
                elixir=elixir,
                roles=frozenset(r.strip() for r in roles.split(",") if r.strip()),
                archetypes=frozenset(a.strip() for a in archetypes.split(",") if a.strip()),
                synergies=tuple(to_key(s) for s in synergies.split(",") if s.strip()),
                weak_to=tuple(to_key(w) for w in weak_to.split(",") if w.strip()),
            )

    def with_catalog(self, catalog: dict[str, dict[str, Any]]) -> "KnowledgeBase":
        """Copie la base en utilisant les coûts officiels de l'API.

        Les cartes inconnues de la table de règles sont ajoutées avec un coût
        officiel et des rôles vides (analyse partielle mais cohérente).
        """
        table: list[tuple[str, int, str, str, str, str]] = []
        for key, meta in self._cards.items():
            elixir = catalog.get(key, {}).get("elixir") or meta.elixir
            table.append(
                (
                    key,
                    int(elixir),
                    ",".join(sorted(meta.roles)),
                    ",".join(sorted(meta.archetypes)),
                    ",".join(meta.synergies),
                    ",".join(meta.weak_to),
                )
            )
        for key, info in catalog.items():
            if key not in self._cards:
                table.append((key, int(info.get("elixir") or 3), "", "", "", ""))
        return KnowledgeBase(table)

    def get(self, key: str) -> CardMeta:
        """Retourne les métadonnées (valeur par défaut pour une carte inconnue)."""
        return self._cards.get(to_key(key)) or CardMeta(
            key=to_key(key), elixir=3, roles=frozenset({"unknown"}),
            archetypes=frozenset(), synergies=(), weak_to=(),
        )

    def elixir(self, key: str) -> int:
        return self.get(key).elixir

    def has_role(self, key: str, role: str) -> bool:
        return role in self.get(key).roles

    def is_win_condition(self, key: str) -> bool:
        return self.has_role(key, "win_condition")

    def is_spell(self, key: str) -> bool:
        return self.has_role(key, "spell")

    def is_building(self, key: str) -> bool:
        return self.has_role(key, "building")

    def has_air_defense(self, key: str) -> bool:
        return self.has_role(key, "air_defense")

    def archetype_label(self, archetype: str) -> str:
        return _ARCHETYPE_LABELS.get(archetype, archetype.replace("_", " ").title())

    def synergy_pairs(self, keys: Iterable[str]) -> list[tuple[str, str]]:
        """Paires de cartes qui se synergisent (dans un sens ou l'autre)."""
        keys = [to_key(k) for k in keys]
        pairs: list[tuple[str, str]] = []
        for i, first in enumerate(keys):
            for second in keys[i + 1 :]:
                if second in self.get(first).synergies or first in self.get(second).synergies:
                    pairs.append((first, second))
        return pairs

    def synergy_score(self, keys: Iterable[str]) -> int:
        return len(self.synergy_pairs(keys))

    def weaknesses_for(self, keys: Iterable[str]) -> set[str]:
        """Cartes adverses qui menacent le deck."""
        threats: set[str] = set()
        for key in keys:
            threats.update(self.get(key).weak_to)
        return threats

    def dominant_archetypes(self, keys: Iterable[str], limit: int = 2) -> list[str]:
        scores: dict[str, int] = {}
        for key in keys:
            for archetype in self.get(key).archetypes:
                scores[archetype] = scores.get(archetype, 0) + 1
        ranked = sorted(scores.items(), key=lambda item: (-item[1], item[0]))
        return [name for name, _ in ranked[:limit]]


KB = KnowledgeBase()
