"""Écrit les noms français officiels des cartes dans mobile/www/js/french.js."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "mobile" / "www" / "js" / "french.js"

NAMES = {
    "archer_queen": "Reine des archers", "archers": "Archères", "arrows": "Flèches",
    "baby_dragon": "Bébé dragon", "balloon": "Ballon", "bandit": "Bandit",
    "barbarian_barrel": "Fût à barbares", "barbarian_hut": "Cabane de barbares",
    "barbarians": "Barbares", "bats": "Chauves-souris",
    "battle_healer": "Guérisseuse de combat", "battle_ram": "Bélier de combat",
    "berserker": "Berserker", "bomb_tower": "Tour de bombes", "bomber": "Bombardier",
    "boss_bandit": "Bandit suprême", "bowler": "Boueur", "cannon": "Canon",
    "cannon_cart": "Char à canon", "clone": "Clonage", "dark_prince": "Prince sombre",
    "dart_goblin": "Gobelin lance-fléchettes", "earthquake": "Séisme",
    "electro_dragon": "Dragon électrique", "electro_giant": "Géant électrique",
    "electro_spirit": "Esprit électrique", "electro_wizard": "Électro-sorcier",
    "elite_barbarians": "Barbares d'élite", "elixir_collector": "Collecteur d'élixir",
    "elixir_golem": "Golem d'élixir", "executioner": "Bourreau",
    "fire_spirit": "Esprit de feu", "fireball": "Boule de feu",
    "firecracker": "Artificier", "fisherman": "Pêcheur",
    "flying_machine": "Machine volante", "freeze": "Gel", "furnace": "Fournaise",
    "giant": "Géant", "giant_skeleton": "Squelette géant",
    "giant_snowball": "Boule de neige géante", "goblin_barrel": "Fût à gobelins",
    "goblin_cage": "Cage à gobelins", "goblin_curse": "Malédiction des gobelins",
    "goblin_demolisher": "Démolisseur gobelin", "goblin_drill": "Foreuse de gobelins",
    "goblin_gang": "Gang de gobelins", "goblin_giant": "Géant gobelin",
    "goblin_hut": "Cabane de gobelins", "goblin_machine": "Machine gobeline",
    "goblins": "Gobelins", "goblinstein": "Goblinstein",
    "golden_knight": "Chevalier doré", "golem": "Golem", "graveyard": "Cimetière",
    "guards": "Gards", "heal_spirit": "Esprit de soin",
    "hog_rider": "Chevaucheur de cochon", "hunter": "Chasseur",
    "ice_golem": "Golem de glace", "ice_spirit": "Esprit de glace",
    "ice_wizard": "Sorcier de glace", "inferno_dragon": "Dragon de l'enfer",
    "inferno_tower": "Tour de l'enfer", "knight": "Chevalier",
    "lava_hound": "Molosse de lave", "lightning": "Foudre",
    "little_prince": "Petit prince", "lumberjack": "Bûcheron",
    "magic_archer": "Archer magique", "mega_knight": "Méga-chevalier",
    "mega_minion": "Méga-minion", "mighty_miner": "Mineur puissant",
    "miner": "Mineur", "mini_p_e_k_k_a": "Mini P.E.K.K.A",
    "minion_giant": "Minion géant", "minion_horde": "Horde de minions",
    "minions": "Minions", "mirror": "Miroir", "monk": "Moine",
    "mortar": "Mortier", "mother_witch": "Mère sorcière",
    "musketeer": "Mousquetaire", "night_witch": "Sorcière nocturne",
    "p_e_k_k_a": "P.E.K.K.A", "phoenix": "Phénix", "poison": "Poison",
    "prince": "Prince", "princess": "Princesse", "rage": "Rage",
    "ram_rider": "Chevaucheuse de bélier", "rascals": "Coquins",
    "rocket": "Fusée", "ronin": "Ronin", "royal_delivery": "Livraison royale",
    "royal_ghost": "Fantôme royal", "royal_giant": "Géant royal",
    "royal_hogs": "Cochons royaux", "royal_recruits": "Recrues royales",
    "rune_giant": "Géant runique", "skeleton_army": "Armée de squelettes",
    "skeleton_barrel": "Fût de squelettes", "skeleton_dragons": "Dragons squelettes",
    "skeleton_king": "Roi squelette", "skeletons": "Squelettes",
    "sparky": "Sparky", "spear_goblins": "Gobelins à lances",
    "spirit_empress": "Impératrice des esprits", "suspicious_bush": "Buisson suspect",
    "tesla": "Tesla", "the_log": "La bûche", "three_musketeers": "Trois mousquetaires",
    "tombstone": "Pierre tombale", "tornado": "Tornade", "valkyrie": "Valkyrie",
    "vines": "Vignes", "void": "Néant", "wall_breakers": "Briseurs de murs",
    "witch": "Sorcière", "wizard": "Sorcier", "x_bow": "Arc-X",
    "zap": "Zap", "zappies": "Zappies",
}

OUT.write_text(
    "window.CR_FR = " + json.dumps(NAMES, ensure_ascii=False, indent=2, sort_keys=True) + ";\n",
    encoding="utf-8",
)
print("noms français écrits:", len(NAMES))
