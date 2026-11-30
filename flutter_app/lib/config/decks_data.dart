/// Définitions pédagogiques des decks The Golden Beast.
///
/// Source de vérité : `mobile/www/js/engine.js` (`STRATEGY_GUIDE`,
/// `ATTACK_NOTES`, `SKILL_NOTES`, `META_NOTES`, `VARIANT_POOL`) et
/// `mobile/www/js/french.js` via `config/french_cards.dart`.
///
/// `mobile/www/js/gb-decks.js` fournit les outils du builder (diagnostic,
/// favoris, comparateur) mais aucune liste de decks : les 11 archétypes
/// ci-dessous sont ceux que l'ancien écran WebView affichait.
///
/// Aucune clé historique n'est renommée. Les libellés affichés sont résolus
/// à partir de [FrenchCards] (noms français officiels, 123 entrées).
library;
import 'french_cards.dart';

/// Un archétype de deck, avec ses explications et sa liste de référence.
class DeckDefinition {
  const DeckDefinition({
    required this.id,
    required this.name,
    required this.cards,
    required this.cycleStrategy,
    required this.secondStrategy,
    required this.synergy,
    required this.attackSteps,
    required this.skillNote,
    required this.meta,
  });

  /// Identifiant stable de l'archétype (clé de `STRATEGY_GUIDE`).
  final String id;

  /// Nom français affiché (ex. « Cycle rapide »).
  final String name;

  /// Les 8 clés historiques du deck de référence.
  final List<String> cards;

  /// « Comment jouer » : principe de cycle / plan de jeu principal.
  final String cycleStrategy;

  /// Deuxième stratégie : pourquoi l'archétype gagne et quand l'appliquer.
  final String secondStrategy;

  /// Texte de synergie clé, tel que dans `STRATEGY_GUIDE.synergy`.
  final String synergy;

  /// Mode d'emploi offensif pas à pas (`ATTACK_NOTES`, sans numérotation).
  final List<String> attackSteps;

  /// Conseil de maîtrise (`SKILL_NOTES`).
  final String skillNote;

  /// Observation de méta (`META_NOTES`, novembre 2026).
  final String meta;

  /// Synergies découpées en éléments lisibles (séparateur `;` de la source).
  List<String> get synergies => synergy
      .split(';')
      .map((part) => part.trim())
      .where((part) => part.isNotEmpty)
      .toList(growable: false);

  /// Noms français des cartes, prêts à afficher.
  List<String> get cardNames =>
      cards.map(DecksData.cardName).toList(growable: false);

  /// Les 8 variantes générées à partir du deck de référence.
  List<List<String>> get variants => DecksData.variantsOf(this);

  int get cardCount => cards.length;
}

/// Accès hors ligne aux decks, sans dépendance ni réseau.
class DecksData {
  const DecksData._();

  /// Alias historique présent dans `STRATEGY_GUIDE.control` mais absent de
  /// `french.js` : la clé officielle est `p_e_k_k_a`.
  static const Map<String, String> aliases = <String, String>{
    'pekka': 'p_e_k_k_a',
  };

  /// Pool de variantes, copie exacte de `engine.js` (`VARIANT_POOL`).
  static const List<String> variantPool = <String>[
    'firecracker',
    'archers',
    'knight',
    'royal_hogs',
    'goblin_drill',
    'zappies',
    'heal_spirit',
    'arrows',
    'bats',
    'valkyrie',
    'wall_breakers',
    'skeleton_army',
    'princess',
    'electro_spirit',
    'giant',
    'p_e_k_k_a',
    'minions',
    'dark_prince',
    'tornado',
    'lightning',
    'poison',
    'freeze',
    'rage',
    'clone',
  ];

  /// Les 11 archétypes, dans l'ordre de l'ancien guide intégré.
  static const List<DeckDefinition> decks = <DeckDefinition>[
    DeckDefinition(
      id: 'cycle',
      name: 'Cycle rapide',
      cards: <String>[
        'hog_rider',
        'musketeer',
        'cannon_evo',
        'ice_spirit',
        'skeletons',
        'fireball',
        'the_log',
        'ice_golem',
      ],
      cycleStrategy:
          'Défendre à bas coût, puis relancer la win condition avant que '
          "l'adversaire n'ait récupéré son élixir.",
      secondStrategy:
          'Le deck tourne très vite : vous revoyez vos cartes plus souvent '
          "et vous punissez les decks lents qui n'ont pas encore leur défense.",
      synergy:
          'Canon + Mousquetaire arrêtent la plupart des pushes ; Esprit de '
          'glace et Squelettes ne coûtent que 1 élixir et recyclent le deck.',
      attackSteps: <String>[
        "Défendez le moins cher possible (Canon, Esprits, Squelettes) pour "
            "garder un avantage d'élixir.",
        'Laissez la défense adverse dépenser, puis envoyez votre win '
            'condition derrière elle.',
        "Alternez les deux lanes pour empêcher l'adversaire de rotation sa "
            'défense.',
        "Recommencez avant qu'il n'ait récupéré son élixir : la répétition "
            'est votre arme.',
      ],
      skillNote:
          "Deck de cycle : vous devez défendre à bas coût et relancer au bon "
          'moment. Le deck ne gagne pas tout seul.',
      meta:
          'Méta nov. 2026 : Évolution Canon (très jouée, 50 % en haut '
          'niveau) et cycle à 2,8-3,2 élixir. Les Héros Géant / Magicien de '
          'glace sont les ajouts les plus polyvalents.',
    ),
    DeckDefinition(
      id: 'hog_cycle',
      name: 'Hog Cycle',
      cards: <String>[
        'hog_rider',
        'ice_golem',
        'musketeer',
        'cannon_evo',
        'ice_spirit',
        'skeletons',
        'fireball',
        'the_log',
      ],
      cycleStrategy:
          'Envoyer le Chevaucheur de cochon dès que la défense adverse est '
          'épuisée.',
      secondStrategy:
          'À 4 élixir, le Cochon est la win condition la plus rapide : en le '
          'relançant souvent, vous forcez l’adversaire à dépenser plus que '
          'vous.',
      synergy:
          'Golem de glace tank les tirs pendant que la Mousquetaire nettoie '
          '; Boule de feu et La bûche dégagent les défenseurs.',
      attackSteps: <String>[
        'Défendez d’abord avec Golem de glace + Mousquetaire en gardant au '
            'moins 4 élixir.',
        'Dès que leur défense (Canon/Tour infernale) a été dépensée, posez '
            'le Chevaucheur de cochon sur l’autre lane.',
        'Ajoutez un Esprit de glace ou des Squelettes pour bloquer les '
            'troupes qui répondent.',
        'Boule de feu / La bûche dégagent le chemin.',
        'Relancez le Cochon toutes les 6-8 secondes.',
      ],
      skillNote:
          'Hog Cycle : votre timing et votre lecture de la défense décident '
          'du résultat.',
      meta:
          'Méta nov. 2026 : Bélier de combat évo est la win condition la '
          'plus présente ; Hog reste une valeur sûre en cycle. Canon évo '
          'sécurise la défense.',
    ),
    DeckDefinition(
      id: 'beatdown',
      name: 'Beatdown',
      cards: <String>[
        'giant_evo',
        'baby_dragon',
        'mega_minion',
        'lightning',
        'tombstone',
        'battle_ram_evo',
        'fireball',
        'zap',
      ],
      cycleStrategy:
          'Construire une grosse attaque derrière un tank et détruire la '
          'tour en une ou deux vagues.',
      secondStrategy:
          'Le tank absorbe les dégâts pendant que le soutien élimine les '
          'défenses : une fois la défense adverse tombée, la tour suit.',
      synergy:
          "Golem + Bébé dragon / Méga gargouille ; Foudre détruit les tours "
          "d'inferno et les bâtiments.",
      attackSteps: <String>[
        "Attendez l'avantage d'élixir (ne posez pas le tank dans le vide).",
        'Posez le tank en fond de terrain, une lane, puis ajoutez le soutien '
            'à distance derrière lui.',
        'Détruisez la défense adverse avec Foudre / Boule de feu avant '
            "qu'elle ne touche le tank.",
        'Quand la tour tombe, basculez immédiatement sur l’autre lane avec '
            'le soutien restant.',
        'Ne défendez que le nécessaire pendant la montée.',
      ],
      skillNote:
          'Beatdown : choisissez le bon moment pour poser le tank et '
          'protégez le soutien.',
      meta:
          'Méta nov. 2026 : Évolution Géant (enrages et laisse une traînée '
          'de Fury) et Bélier de combat évo. Ces deux évolutions occupent '
          'les 2 slots autorisés.',
    ),
    DeckDefinition(
      id: 'golem_beatdown',
      name: 'Golem Beatdown',
      cards: <String>[
        'golem',
        'baby_dragon',
        'ice_wizard_hero',
        'lightning',
        'tombstone',
        'elixir_collector',
        'fireball',
        'zap',
      ],
      cycleStrategy:
          'Poser le Golem en fond de terrain, accumuler du soutien, puis '
          'écraser une lane.',
      secondStrategy:
          'Le Golem est le tank le plus résistant : avec un soutien à '
          'distance, il force l’adversaire à dépenser toute sa défense sur '
          'une seule lane.',
      synergy:
          "Golem + Bébé dragon / Méga gargouille / Foudre : le dragon "
          "nettoie les groupes et Foudre supprime Tour de l'enfer.",
      attackSteps: <String>[
        'Placez le Golem tout en fond de votre tour, jamais sur le pont.',
        'Construisez la vague derrière : Bébé dragon, Méga gargouille, puis '
            'sorts.',
        "Foudre sur la Tour de l'enfer / bâtiments dès qu'ils apparaissent.",
        "Couvrez l'autre lane avec un tombstone ou un petit défenseur.",
        'Une fois la première tour détruite, transformez le Golem restant '
            'en deuxième poussée.',
      ],
      skillNote:
          'Golem Beatdown : la patience fait la différence, ne gâchez pas '
          'le soutien en défense.',
      meta:
          'Méta nov. 2026 : Golem reste une win condition majeure ; Héros '
          'Magicien de glace apporte un contrôle aérien rare dans un deck '
          'lourd.',
    ),
    DeckDefinition(
      id: 'control',
      name: 'Contrôle',
      cards: <String>[
        'pekka',
        'executioner',
        'tornado',
        'royal_ghost',
        'musketeer_evo',
        'poison',
        'the_log',
        'battle_ram',
      ],
      cycleStrategy:
          "Défendre activement, garder un avantage d'élixir, puis punir avec "
          'une contre-attaque.',
      secondStrategy:
          "Vous laissez l'adversaire dépenser en premier, vous défendez avec "
          "un coût inférieur, puis vous transformez cet avantage en dégâts "
          'de tour.',
      synergy:
          'Bourreau + Tornade regroupent et éliminent ; Fantôme royal et '
          'Mousquetaire finissent les survivants.',
      attackSteps: <String>[
        'Ne commencez pas l’attaque : laissez l’adversaire pousser.',
        'Défendez avec Bourreau + Tornade pour tout regrouper, puis finissez '
            'avec Fantôme royal ou Mousquetaire.',
        "L'élixir gagné devient votre contre-attaque : lancez Bélier de "
            "combat ou P.E.K.K.A dès que la défense adverse est "
            'désorganisée.',
        'Poison sur la tour et les défenseurs.',
        'Répétez : chaque bon échange rapporte des dégâts.',
      ],
      skillNote:
          'Contrôle : vous gagnez en défendant mieux que l’adversaire, '
          'chaque échange compte.',
      meta:
          'Méta nov. 2026 : Évolutions Chevalier (meilleur winrate) et '
          'Fournaise (52,8 %) dominent le contrôle ; Mousquetaire évo '
          'punish les approches.',
    ),
    DeckDefinition(
      id: 'siege',
      name: 'Siège',
      cards: <String>[
        'x_bow',
        'tesla_evo',
        'knight',
        'archers',
        'fireball',
        'the_log',
        'ice_spirit',
        'skeletons',
      ],
      cycleStrategy:
          'Protéger un bâtiment de siège qui attaque la tour à distance.',
      secondStrategy:
          "Vous n'avez pas à traverser le terrain : votre bâtiment inflige "
          'des dégâts constants pendant que vous défendez le contre-push.',
      synergy:
          'Arc-X + Tesla / Canon forment un mur ; La bûche et Boule de feu '
          'dégagent les cartes qui approchent.',
      attackSteps: <String>[
        'Protégez votre Arc-X / Mortier avec Tesla ou Canon placés au '
            'centre.',
        'Attendez que l’adversaire dépense sa réponse avant de poser le '
            'bâtiment de siège.',
        'Défendez le contre-push avec des cartes à faible coût, sans toucher '
            'au bâtiment.',
        'Boule de feu et La bûche éliminent les troupes qui s’approchent.',
        'Quand la tour est à portée, laissez le bâtiment finir le travail.',
      ],
      skillNote:
          'Siège : la précision prime, protégez le bâtiment sans '
          'sur-engager.',
      meta:
          'Méta nov. 2026 : Mortier évo est le deck S+ du moment (55,6 % en '
          'Path of Legends). Tesla évo protège efficacement un Arc-X.',
    ),
    DeckDefinition(
      id: 'bridge_spam',
      name: 'Bridge Spam',
      cards: <String>[
        'battle_ram_evo',
        'bandit',
        'electro_wizard_hero',
        'valkyrie',
        'fireball',
        'the_log',
        'minions',
        'dark_prince',
      ],
      cycleStrategy:
          "Exercer une pression constante sur le pont avec des cartes à bon "
          "rapport d'élixir.",
      secondStrategy:
          "L'adversaire doit répondre en permanence : il n'a jamais le "
          "temps de construire son propre push et finit par dépenser trop.",
      synergy:
          'Bélier de combat + Bandit forcent la défense ; Électro-sorcier '
          'et Foudre punissent les réponses groupées.',
      attackSteps: <String>[
        'Exercez une pression permanente sur le pont avec Bélier de combat '
            'et Bandit.',
        'Forcez l’adversaire à répondre des deux côtés sans jamais lui '
            'laisser construire son push.',
        'Électro-sorcier et Foudre punissent les groupes de défenseurs.',
        'Dès qu’il sur-dépense pour arrêter une vague, relancez de '
            "l'autre côté.",
        'Ne défendez pas passivement : votre meilleure défense est la '
            'pression.',
      ],
      skillNote:
          "Bridge Spam : décidez quand pousser et quand défendre ; l'élixir "
          'est tout.',
      meta:
          'Méta nov. 2026 : Bélier de combat évo (50,5 %) et Héros '
          'Électromagicien (58,2 % en forme Héros) forment le cœur des '
          'listes S+.',
    ),
    DeckDefinition(
      id: 'miner_chip',
      name: 'Miner Chip',
      cards: <String>[
        'miner',
        'poison',
        'goblin_barrel_evo',
        'skeleton_army',
        'bats',
        'fireball',
        'the_log',
        'musketeer_hero',
      ],
      cycleStrategy:
          'Envoyer le Mineur directement sur la tour pour grappiller des '
          'dégâts sans gros push.',
      secondStrategy:
          "Le Mineur peut être placé n'importe où : vous choisissez le "
          'meilleur moment pour frapper et vous accumulez des dégâts de '
          'chip.',
      synergy:
          'Mineur + Poison punissent la défense ; Fût à gobelins et Ballon à '
          'squelettes forcent des réponses supplémentaires.',
      attackSteps: <String>[
        'Placez le Mineur sur la tour, jamais sur la défense au début.',
        'Ajoutez Poison sur les troupes qui viennent l’arrêter.',
        'Alternez les placements pour empêcher l’adversaire d’anticiper.',
        'Fût à gobelins / Ballon à squelettes lancés dans l’autre lane '
            'forcent des réponses supplémentaires.',
        'Accumulez les petits dégâts jusqu’à la fin du match, sans jamais '
            'faire de gros push.',
      ],
      skillNote:
          'Miner Chip : le Mineur harcèle, mais c’est vous qui choisissez la '
          'tour et le moment.',
      meta:
          'Méta nov. 2026 : Fût à gobelins évo et Héros Mousquetaire sont '
          'les variantes les plus jouées en chip ; Graveyard + Poison reste '
          'en hausse.',
    ),
    DeckDefinition(
      id: 'logbait',
      name: 'Logbait',
      cards: <String>[
        'goblin_barrel_evo',
        'princess',
        'goblin_gang',
        'skeleton_army',
        'ice_spirit',
        'fireball',
        'the_log',
        'valkyrie',
      ],
      cycleStrategy:
          'Présenter plusieurs cibles pour La bûche afin que l’adversaire '
          'gaspille son sort.',
      secondStrategy:
          'Quand La bûche est utilisée sur un appât, le Fût à gobelins '
          'devient quasiment impossible à arrêter et détruit la tour.',
      synergy:
          'Princesse, Fût à gobelins et Gang de gobelins forcent La bûche ; '
          'une fois le sort dépensé, le Fût passe librement.',
      attackSteps: <String>[
        'Présentez Princesse, Gang de gobelins ou Fût à gobelins pour '
            'provoquer La bûche adverse.',
        'Dès que La bûche est dépensée sur un appât, envoyez le Fût à '
            'gobelins sur la tour.',
        'Skeleton Army protège le Fût contre les troupes.',
        'Si l’adversaire garde son sort, changez de lane et recommencez.',
        'Boule de feu punit les défenseurs groupés.',
      ],
      skillNote:
          'Logbait : gérez les appâts pour faire dépenser La bûche adverse.',
      meta:
          'Méta nov. 2026 : Fût à gobelins évo (49,9 %) et Princesse '
          'restent la base du logbait ; La Bûche demeure un sort S-tier.',
    ),
    DeckDefinition(
      id: 'lava_air',
      name: 'Lava / Air',
      cards: <String>[
        'lava_hound',
        'balloon_hero',
        'baby_dragon',
        'inferno_dragon_evo',
        'arrows',
        'lightning',
        'tombstone',
        'fireball',
      ],
      cycleStrategy:
          'Monter une attaque aérienne que les decks terrestres ne peuvent '
          'pas arrêter.',
      secondStrategy:
          'Le Molosse de lave absorbe les tirs pendant que le Ballon et les '
          'troupes volantes détruisent les tours sans être bloquées.',
      synergy:
          'Molosse + Ballon + Bébé dragon ; Flèches nettoient les '
          'Gargouilles et Électro-dragon détruit l’anti-air.',
      attackSteps: <String>[
        'Posez le Molosse de lave en fond de terrain.',
        'Ajoutez Ballon et Bébé dragon derrière lui pour former une vague '
            'aérienne.',
        'Flèches nettoient les Gargouilles et les petits anti-air.',
        'Électro-dragon / Foudre suppriment les tours d’inferno et '
            "l'anti-air lourd.",
        'Une fois la défense aérienne adverse détruite, la vague suivante '
            'traverse sans obstacle.',
      ],
      skillNote:
          'Lava / Air : le Molosse tank, vous décidez du soutien et de la '
          'vague suivante.',
      meta:
          'Méta nov. 2026 : Molosse + Ballon reste une menace ; Héros '
          'Ballon et Dragon infernal évo (50,9 %) renforcent la poussée '
          'aérienne.',
    ),
    DeckDefinition(
      id: 'pekka_control',
      name: 'P.E.K.K.A Contrôle',
      cards: <String>[
        'p_e_k_k_a_evo',
        'battle_ram',
        'bandit',
        'electro_wizard_hero',
        'lightning',
        'fireball',
        'the_log',
        'minions',
      ],
      cycleStrategy:
          'Utiliser la P.E.K.K.A comme défense massive, puis la transformer '
          'en contre-attaque.',
      secondStrategy:
          'La P.E.K.K.A élimine les tanks adverses seule : après la '
          'défense, elle traverse le terrain avec le soutien restant.',
      synergy:
          'P.E.K.K.A + Bélier de combat / Bandit ; Électro-sorcier et '
          'Foudre gèrent les groupes et les bâtiments.',
      attackSteps: <String>[
        'Utilisez la P.E.K.K.A uniquement en défense sur le tank adverse.',
        'Une fois le tank mort, elle avance avec les survivants (Bélier de '
            'combat, Bandit).',
        'Électro-sorcier ralentit les groupes qui essayent de l’arrêter.',
        'Foudre détruit les bâtiments et les tours infernales.',
        'Transformez chaque défense réussie en contre-attaque immédiate.',
      ],
      skillNote:
          'P.E.K.K.A : transformez votre défense en contre-attaque au bon '
          'moment.',
      meta:
          'Méta nov. 2026 : P.E.K.K.A est un top card ladder (54,7 %) ; '
          'P.E.K.K.A évo + Héros Électromagicien transforment la défense '
          'en contre-poussée.',
    ),
  ];

  /// Nom français d'une carte, avec variante Évolution / Héros.
  ///
  /// Reproduit `label()` de `gb-decks.js` et `frName()` de `app.js`, avec
  /// l'alias historique `pekka` → `p_e_k_k_a`.
  static String cardName(String key) {
    var base = key;
    var suffix = '';
    if (base.endsWith('_evo')) {
      base = base.substring(0, base.length - 4);
      suffix = ' Évolution';
    } else if (base.endsWith('_hero')) {
      base = base.substring(0, base.length - 5);
      suffix = ' Héros';
    }
    base = aliases[base] ?? base;
    return '${FrenchCards.name(base)}$suffix';
  }

  /// Recherche un archétype par son identifiant.
  static DeckDefinition? find(String id) {
    for (final deck in decks) {
      if (deck.id == id) return deck;
    }
    return null;
  }

  /// Reproduit `buildVariantDecks()` de `engine.js` (8 listes, dédupliquées).
  static List<List<String>> variantsOf(
    DeckDefinition deck, {
    int count = 8,
  }) {
    final result = <List<String>>[List<String>.from(deck.cards)];
    for (var i = 1; i < count; i++) {
      final candidate = List<String>.from(deck.cards);
      var changes = 0;
      final wanted = i % 2 == 0 ? 2 : 1;
      for (var j = 0; j < variantPool.length && changes < wanted; j++) {
        final card = variantPool[(i * 3 + j) % variantPool.length];
        if (candidate.contains(card)) continue;
        candidate[(i + j) % candidate.length] = card;
        changes++;
      }
      if (!result.any((list) => list.join() == candidate.join())) {
        result.add(candidate);
      }
    }
    return List<List<String>>.unmodifiable(result);
  }
}
