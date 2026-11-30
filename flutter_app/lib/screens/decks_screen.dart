import 'package:flutter/material.dart';

import '../config/decks_data.dart';
import '../theme/app_theme.dart';
import '../widgets/golden_logo.dart';

/// Écran « Decks » pour les membres : 11 archétypes expliqués, recherche par
/// nom de carte, aucune commande de développement.
class DecksScreen extends StatefulWidget {
  const DecksScreen({super.key});

  /// Route suggérée pour le parent (à câbler dans `lib/app.dart`).
  static const String routeName = '/decks';

  @override
  State<DecksScreen> createState() => _DecksScreenState();
}

class _DecksScreenState extends State<DecksScreen> {
  final TextEditingController _search = TextEditingController();
  String _query = '';

  @override
  void dispose() {
    _search.dispose();
    super.dispose();
  }

  /// Ignore les accents et la casse pour « electro » trouver « Électro ».
  static String _normalize(String value) {
    const Map<String, String> accents = <String, String>{
      'à': 'a',
      'â': 'a',
      'ä': 'a',
      'é': 'e',
      'è': 'e',
      'ê': 'e',
      'ë': 'e',
      'î': 'i',
      'ï': 'i',
      'ô': 'o',
      'ö': 'o',
      'ù': 'u',
      'û': 'u',
      'ü': 'u',
      'ç': 'c',
      '’': "'",
      '‘': "'",
    };
    final buffer = StringBuffer();
    for (final rune in value.toLowerCase().runes) {
      final char = String.fromCharCode(rune);
      buffer.write(accents[char] ?? char);
    }
    return buffer.toString();
  }

  List<DeckDefinition> _filtered() {
    final needle = _normalize(_query.trim());
    if (needle.isEmpty) return DecksData.decks;
    return DecksData.decks.where((deck) {
      if (_normalize(deck.name).contains(needle)) return true;
      return deck.cardNames.any((name) => _normalize(name).contains(needle));
    }).toList(growable: false);
  }

  void _openDeck(DeckDefinition deck) {
    Navigator.of(context).push<void>(
      MaterialPageRoute<void>(
        builder: (context) => DeckDetailScreen(deck: deck),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final decks = _filtered();

    return Scaffold(
      appBar: AppBar(title: const Text('Decks')),
      body: SafeArea(
        child: Column(
          children: <Widget>[
            Padding(
              padding: const EdgeInsets.fromLTRB(20, 20, 20, 8),
              child: TextField(
                controller: _search,
                onChanged: (value) => setState(() => _query = value),
                decoration: InputDecoration(
                  hintText: 'Rechercher une carte (ex. Canon, Hog, Foudre)',
                  prefixIcon: const Icon(Icons.search, color: AppTheme.gold),
                  suffixIcon: _query.isEmpty
                      ? null
                      : IconButton(
                          tooltip: 'Effacer la recherche',
                          icon: const Icon(Icons.close),
                          onPressed: () {
                            _search.clear();
                            setState(() => _query = '');
                          },
                        ),
                  border: const OutlineInputBorder(),
                  focusedBorder: const OutlineInputBorder(
                    borderSide: BorderSide(color: AppTheme.gold, width: 2),
                  ),
                ),
              ),
            ),
            Expanded(
              child: ListView(
                padding: const EdgeInsets.fromLTRB(20, 4, 20, 24),
                children: <Widget>[
                  Row(
                    children: <Widget>[
                      const GoldenBeastLogo(size: 52),
                      const SizedBox(width: 12),
                      Expanded(
                        child: Text(
                          '11 façons de jouer, expliquées simplement. '
                          'Choisissez un deck pour voir les cartes, '
                          'le plan de jeu et les synergies.',
                          style: theme.textTheme.bodyMedium,
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 16),
                  Text(
                    _query.trim().isEmpty
                        ? 'Tous les decks (${DecksData.decks.length})'
                        : 'Résultats pour « ${_query.trim()} » (${decks.length})',
                    style: theme.textTheme.titleMedium?.copyWith(
                      color: AppTheme.deepGold,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  const SizedBox(height: 8),
                  ...(decks.isEmpty
                      ? <Widget>[
                          const Padding(
                            padding: EdgeInsets.symmetric(vertical: 32),
                            child: Text(
                              'Aucune carte ne correspond à cette recherche.',
                              textAlign: TextAlign.center,
                            ),
                          ),
                        ]
                      : decks.map<Widget>(
                          (deck) => Card(
                            child: ListTile(
                              leading: Container(
                                width: 40,
                                height: 40,
                                decoration: const BoxDecoration(
                                  shape: BoxShape.circle,
                                  gradient: AppTheme.goldGradient,
                                ),
                                child: const Icon(
                                  Icons.star,
                                  color: Colors.white,
                                  size: 20,
                                ),
                              ),
                              title: Text(
                                deck.name,
                                style: const TextStyle(
                                  fontWeight: FontWeight.bold,
                                ),
                              ),
                              subtitle: Text(
                                '${deck.cardCount} cartes · '
                                '${deck.cardNames.take(3).join(' · ')}…',
                                maxLines: 2,
                              ),
                              trailing: const Icon(
                                Icons.chevron_right,
                                color: AppTheme.gold,
                              ),
                              onTap: () => _openDeck(deck),
                            ),
                          ),
                        )),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}

/// Vue détaillée d'un archétype : explications, synergies et conseils.
class DeckDetailScreen extends StatelessWidget {
  const DeckDetailScreen({super.key, required this.deck});

  /// Route suggérée pour le parent (arguments : [DeckDefinition]).
  static const String routeName = '/decks/detail';

  final DeckDefinition deck;

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);
    final variants = deck.variants;

    return Scaffold(
      appBar: AppBar(title: Text(deck.name)),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.fromLTRB(20, 20, 20, 32),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: <Widget>[
              Container(
                padding: const EdgeInsets.all(18),
                decoration: BoxDecoration(
                  gradient: AppTheme.goldGradient,
                  borderRadius: BorderRadius.circular(16),
                ),
                child: Row(
                  children: <Widget>[
                    const GoldenBeastLogo(size: 64),
                    const SizedBox(width: 14),
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: <Widget>[
                          Text(
                            deck.name,
                            style: theme.textTheme.titleLarge?.copyWith(
                              color: Colors.white,
                              fontWeight: FontWeight.bold,
                            ),
                          ),
                          const SizedBox(height: 4),
                          Text(
                            '${deck.cardCount} cartes · guide du membre',
                            style: theme.textTheme.bodyMedium
                                ?.copyWith(color: Colors.white),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(height: 20),
              _DeckSection(
                title: 'Les cartes du deck',
                child: Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: deck.cardNames
                      .map(
                        (name) => Chip(
                          avatar: const Icon(
                            Icons.star,
                            size: 15,
                            color: AppTheme.gold,
                          ),
                          label: Text(name),
                        ),
                      )
                      .toList(growable: false),
                ),
              ),
              _DeckSection(
                title: 'Comment jouer ce deck (cycle rapide)',
                child: Text(deck.cycleStrategy),
              ),
              _DeckSection(
                title: 'Deuxième stratégie',
                child: Text(deck.secondStrategy),
              ),
              _DeckSection(
                title: 'Synergies',
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: deck.synergies
                      .map(
                        (text) => Padding(
                          padding: const EdgeInsets.only(bottom: 6),
                          child: Row(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: <Widget>[
                              const Icon(
                                Icons.bolt,
                                size: 18,
                                color: AppTheme.gold,
                              ),
                              const SizedBox(width: 8),
                              Expanded(child: Text(text)),
                            ],
                          ),
                        ),
                      )
                      .toList(growable: false),
                ),
              ),
              _DeckSection(
                title: 'Conseils pas à pas',
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: <Widget>[
                    for (var i = 0; i < deck.attackSteps.length; i++)
                      Padding(
                        padding: const EdgeInsets.only(bottom: 8),
                        child: Row(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: <Widget>[
                            CircleAvatar(
                              radius: 13,
                              backgroundColor: AppTheme.gold,
                              child: Text(
                                '${i + 1}',
                                style: const TextStyle(
                                  color: Colors.white,
                                  fontSize: 12,
                                  fontWeight: FontWeight.bold,
                                ),
                              ),
                            ),
                            const SizedBox(width: 10),
                            Expanded(child: Text(deck.attackSteps[i])),
                          ],
                        ),
                      ),
                  ],
                ),
              ),
              _DeckSection(
                title: 'Maîtrise',
                child: Text(deck.skillNote),
              ),
              _DeckSection(
                title: 'Méta · novembre 2026',
                child: Text(deck.meta),
              ),
              Card(
                child: ExpansionTile(
                  leading: const Icon(Icons.auto_awesome, color: AppTheme.gold),
                  title: Text('Variantes (${variants.length})'),
                  subtitle: const Text('Listes dérivées du deck de référence'),
                  children: <Widget>[
                    for (var i = 0; i < variants.length; i++)
                      ListTile(
                        dense: true,
                        leading: CircleAvatar(
                          radius: 14,
                          backgroundColor: AppTheme.deepGold,
                          child: Text(
                            '${i + 1}',
                            style: const TextStyle(
                              color: Colors.white,
                              fontSize: 11,
                            ),
                          ),
                        ),
                        title: Text(
                          variants[i].map(DecksData.cardName).join(' · '),
                          style: theme.textTheme.bodySmall,
                        ),
                      ),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}

class _DeckSection extends StatelessWidget {
  const _DeckSection({required this.title, required this.child});

  final String title;
  final Widget child;

  @override
  Widget build(BuildContext context) => Padding(
        padding: const EdgeInsets.only(bottom: 18),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: <Widget>[
            Text(
              title,
              style: Theme.of(context).textTheme.titleMedium?.copyWith(
                    color: AppTheme.deepGold,
                    fontWeight: FontWeight.bold,
                  ),
            ),
            const SizedBox(height: 8),
            child,
          ],
        ),
      );
}
