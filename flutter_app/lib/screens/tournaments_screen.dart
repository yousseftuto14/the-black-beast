import 'package:flutter/material.dart';

import '../models/live_match.dart';
import '../services/live_match_service.dart';
import '../theme/app_theme.dart';

/// Écran membre : tournois / tableaux locaux, tours et matchs en direct.
/// Même source d'état que l'écran Arènes, sans backend ni outil développeur.
class TournamentsScreen extends StatefulWidget {
  TournamentsScreen({super.key, LiveMatchService? service})
      : service = service ?? LiveMatchService.instance;

  /// Route suggérée pour le câblage dans `app.dart`.
  static const String routeName = '/tournaments';

  final LiveMatchService service;

  @override
  State<TournamentsScreen> createState() => _TournamentsScreenState();
}

class _TournamentsScreenState extends State<TournamentsScreen>
    with TickerProviderStateMixin {
  final TextEditingController _nickController = TextEditingController();
  final TextEditingController _winnerController = TextEditingController();
  String _round = 'quart';

  String? _flashMatchId;
  late final AnimationController _flashController;
  late final Animation<double> _flashAnimation;

  @override
  void initState() {
    super.initState();
    _flashController = AnimationController(
      vsync: this,
      duration: const Duration(milliseconds: 1500),
    );
    _flashAnimation = CurvedAnimation(
      parent: _flashController,
      curve: Curves.easeOutCubic,
    );
    widget.service.liveFlashRevision.addListener(_onLiveFlash);
  }

  void _onLiveFlash() {
    if (!mounted) return;
    setState(() => _flashMatchId = widget.service.lastLiveMatchId.value);
    _flashController.forward(from: 0);
  }

  @override
  void dispose() {
    widget.service.liveFlashRevision.removeListener(_onLiveFlash);
    _flashController.dispose();
    _nickController.dispose();
    _winnerController.dispose();
    super.dispose();
  }

  String get _nick => _nickController.text.trim();

  void _run(VoidCallback action, String message) {
    try {
      action();
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text(message), duration: const Duration(seconds: 2)),
      );
    } on LiveMatchException catch (error) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Impossible : ${error.message}')),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Tournois')),
      body: SafeArea(
        child: ValueListenableBuilder<List<LiveMatch>>(
          valueListenable: widget.service.matches,
          builder: (context, matches, _) {
            final active = matches
                .where((match) => match.status != LiveMatchStatus.closed)
                .toList(growable: false);
            final live = active.where((match) => match.isLive).toList(growable: false);
            return ListView(
              padding: const EdgeInsets.all(16),
              children: <Widget>[
                const Text(
                  'Tableaux simulés sur cet appareil : aucun serveur, aucun résultat inventé. '
                  'Les matchs en direct clignotent en vert.',
                  style: TextStyle(fontSize: 13, color: Color(0xFF6B5B3A)),
                ),
                const SizedBox(height: 12),
                Card(
                  child: Padding(
                    padding: const EdgeInsets.all(14),
                    child: TextField(
                      controller: _nickController,
                      onChanged: (_) => setState(() {}),
                      decoration: const InputDecoration(
                        labelText: 'Votre pseudo (créateur du tournoi)',
                        prefixIcon: Icon(Icons.person_outline),
                        border: OutlineInputBorder(),
                      ),
                    ),
                  ),
                ),
                const SizedBox(height: 14),
                Text(
                  'En direct (${live.length})',
                  style: Theme.of(context).textTheme.titleMedium?.copyWith(
                        color: const Color(0xFF12924A),
                        fontWeight: FontWeight.bold,
                      ),
                ),
                const SizedBox(height: 8),
                if (live.isEmpty)
                  const Card(
                    child: Padding(
                      padding: EdgeInsets.all(16),
                      child: Text(
                        'Aucun combat en direct. Verrouillez les 8 cases d’une arène pour le lancer.',
                        textAlign: TextAlign.center,
                      ),
                    ),
                  ),
                ...live.map((match) => _liveSummaryCard(match)),
                const SizedBox(height: 14),
                Text(
                  'Tournois locaux (${active.length})',
                  style: Theme.of(context).textTheme.titleMedium?.copyWith(
                        color: AppTheme.deepGold,
                        fontWeight: FontWeight.bold,
                      ),
                ),
                const SizedBox(height: 8),
                if (active.isEmpty)
                  const Card(
                    child: Padding(
                      padding: EdgeInsets.all(18),
                      child: Text(
                        'Aucun tournoi local. Créez une arène depuis l’écran Arènes.',
                        textAlign: TextAlign.center,
                      ),
                    ),
                  ),
                ...active.map((match) => _bracketCard(context, match)),
              ],
            );
          },
        ),
      ),
    );
  }

  Widget _liveSummaryCard(LiveMatch match) {
    return AnimatedBuilder(
      animation: _flashAnimation,
      builder: (context, _) {
        // Lecture à chaque tick pour un clignotement réellement animé.
        final flash = match.id == _flashMatchId ? _flashAnimation.value : 0.0;
        return Card(
          color: Color.lerp(
            Theme.of(context).cardColor,
            const Color(0xFFBFF0CF),
            flash,
          ),
          margin: const EdgeInsets.only(bottom: 8),
          child: ListTile(
            leading: const Icon(Icons.sports_esports, color: Color(0xFF12924A)),
            title: Text(match.arena),
            subtitle: Text(
              '${match.mode} · ${match.occupiedCount}/${match.capacity} inscrits',
            ),
            trailing: const _LivePulse(),
          ),
        );
      },
    );
  }

  Widget _bracketCard(BuildContext context, LiveMatch match) {
    return Card(
      margin: const EdgeInsets.only(bottom: 12),
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: <Widget>[
            Row(
              children: <Widget>[
                const Icon(Icons.emoji_events, color: AppTheme.gold),
                const SizedBox(width: 8),
                Expanded(
                  child: Text(
                    match.arena,
                    style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16),
                  ),
                ),
                _StatusBadge(status: match.status),
              ],
            ),
            const SizedBox(height: 8),
            Wrap(
              spacing: 6,
              runSpacing: 6,
              children: <Widget>[
                _Pill(label: match.mode),
                _Pill(label: '${match.lockedCount} place(s) prête(s)'),
                if (match.winner != null)
                  _Pill(label: '👑 ${match.winner}', gold: true),
              ],
            ),
            const SizedBox(height: 12),
            _Bracket(match: match),
            if (_isOwner(match) && !match.status.isTerminal) ...<Widget>[
              const Divider(height: 18),
              _ResultForm(
                round: _round,
                winner: _winnerController.text,
                onRoundChanged: (value) =>
                    setState(() => _round = value ?? 'quart'),
                onWinnerChanged: (_) => setState(() {}),
                winnerController: _winnerController,
                onSubmit: () => _run(
                  () {
                    widget.service.recordResult(
                      match.id,
                      _round,
                      _winnerController.text,
                      operator: _nick,
                    );
                    _winnerController.clear();
                  },
                  _round == 'finale'
                      ? 'Couronne décernée localement !'
                      : 'Résultat enregistré localement.',
                ),
              ),
            ],
          ],
        ),
      ),
    );
  }

  bool _isOwner(LiveMatch match) =>
      _nick.isNotEmpty && match.owner.toLowerCase() == _nick.toLowerCase();
}

/// Tableau en 4 tours, fidèle aux libellés de la WebView historique.
class _Bracket extends StatelessWidget {
  const _Bracket({required this.match});

  final LiveMatch match;

  @override
  Widget build(BuildContext context) {
    final entries = match.participants
        .map(
          (p) => p.partner == null || p.partner!.isEmpty
              ? p.nick
              : '${p.nick} + ${p.partner}',
        )
        .toList(growable: false);
    final rounds = <_RoundData>[
      _RoundData(liveRoundLabel('qualifications'), entries),
      _RoundData(liveRoundLabel('quart'), _slotValues(match, 'quart')),
      _RoundData(liveRoundLabel('demi'), _slotValues(match, 'demi')),
      _RoundData(liveRoundLabel('finale'), _slotValues(match, 'finale')),
    ];
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        for (final round in rounds)
          Padding(
            padding: const EdgeInsets.only(bottom: 8),
            child: Container(
              padding: const EdgeInsets.all(8),
              decoration: BoxDecoration(
                color: const Color(0xFFFBF4DF),
                border: Border.all(color: const Color(0xFFC9A227)),
                borderRadius: BorderRadius.circular(10),
              ),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: <Widget>[
                  Text(
                    round.label,
                    style: const TextStyle(
                      fontSize: 11,
                      fontWeight: FontWeight.bold,
                      color: AppTheme.deepGold,
                    ),
                  ),
                  const SizedBox(height: 6),
                  Wrap(
                    spacing: 6,
                    runSpacing: 6,
                    children: [
                      for (final value in round.slots)
                        Container(
                          padding: const EdgeInsets.symmetric(
                            horizontal: 8,
                            vertical: 4,
                          ),
                          decoration: BoxDecoration(
                            color: value.startsWith('👑')
                                ? const Color(0xFFE4F6E9)
                                : Colors.white,
                            border: Border.all(
                              color: value.startsWith('👑')
                                  ? const Color(0xFF12924A)
                                  : const Color(0xFFD9C48A),
                            ),
                            borderRadius: BorderRadius.circular(8),
                          ),
                          child: Text(
                            value,
                            style: const TextStyle(fontSize: 10),
                          ),
                        ),
                    ],
                  ),
                ],
              ),
            ),
          ),
      ],
    );
  }

  /// Un résultat n'est affiché que s'il a réellement été enregistré localement.
  List<String> _slotValues(LiveMatch match, String round) {
    final winner = match.results[round];
    final value = winner == null || winner.isEmpty ? '— vs —' : '👑 $winner';
    return List<String>.filled(round == 'quart' ? 4 : round == 'demi' ? 2 : 1, value);
  }
}

class _RoundData {
  const _RoundData(this.label, this.slots);

  final String label;
  final List<String> slots;
}

class _ResultForm extends StatelessWidget {
  const _ResultForm({
    required this.round,
    required this.winner,
    required this.onRoundChanged,
    required this.onWinnerChanged,
    required this.winnerController,
    required this.onSubmit,
  });

  final String round;
  final String winner;
  final ValueChanged<String?> onRoundChanged;
  final ValueChanged<String> onWinnerChanged;
  final TextEditingController winnerController;
  final VoidCallback onSubmit;

  @override
  Widget build(BuildContext context) => Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: <Widget>[
          const Text(
            'Enregistrer un résultat (créateur)',
            style: TextStyle(fontSize: 12, fontWeight: FontWeight.bold),
          ),
          const SizedBox(height: 8),
          DropdownButtonFormField<String>(
            value: round,
            decoration: const InputDecoration(
              labelText: 'Tour',
              border: OutlineInputBorder(),
            ),
            items: const <DropdownMenuItem<String>>[
              DropdownMenuItem<String>(value: 'quart', child: Text('Quarts de finale')),
              DropdownMenuItem<String>(value: 'demi', child: Text('Demi-finales')),
              DropdownMenuItem<String>(value: 'finale', child: Text('Finale 👑')),
            ],
            onChanged: onRoundChanged,
          ),
          const SizedBox(height: 8),
          TextField(
            controller: winnerController,
            onChanged: onWinnerChanged,
            decoration: const InputDecoration(
              labelText: 'Pseudo du gagnant',
              border: OutlineInputBorder(),
            ),
          ),
          const SizedBox(height: 8),
          FilledButton.icon(
            onPressed: winner.trim().isEmpty ? null : onSubmit,
            icon: const Icon(Icons.check),
            label: const Text('Valider le résultat'),
          ),
        ],
      );
}

class _StatusBadge extends StatelessWidget {
  const _StatusBadge({required this.status});

  final LiveMatchStatus status;

  @override
  Widget build(BuildContext context) {
    final color = switch (status) {
      LiveMatchStatus.live => const Color(0xFF12924A),
      LiveMatchStatus.forming => AppTheme.gold,
      LiveMatchStatus.finished => const Color(0xFF6A4FB3),
      LiveMatchStatus.closed => Colors.grey.shade600,
      LiveMatchStatus.waiting => const Color(0xFF8A6A2F),
    };
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
      decoration: BoxDecoration(
        color: color,
        borderRadius: BorderRadius.circular(99),
      ),
      child: Text(
        status.label,
        style: const TextStyle(
          color: Colors.white,
          fontSize: 10,
          fontWeight: FontWeight.bold,
        ),
      ),
    );
  }
}

class _Pill extends StatelessWidget {
  const _Pill({required this.label, this.gold = false});

  final String label;
  final bool gold;

  @override
  Widget build(BuildContext context) => Container(
        padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
        decoration: BoxDecoration(
          color: gold ? const Color(0xFFFFE9B0) : const Color(0xFFF2E9D2),
          borderRadius: BorderRadius.circular(99),
        ),
        child: Text(label, style: const TextStyle(fontSize: 11)),
      );
}

/// Clignotement vert des matchs en direct (cf. `.combat-dot` côté WebView).
class _LivePulse extends StatefulWidget {
  const _LivePulse();

  @override
  State<_LivePulse> createState() => _LivePulseState();
}

class _LivePulseState extends State<_LivePulse> with SingleTickerProviderStateMixin {
  late final AnimationController _controller = AnimationController(
    vsync: this,
    duration: const Duration(milliseconds: 1000),
  )..repeat(reverse: true);

  @override
  void dispose() {
    _controller.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => FadeTransition(
        opacity: Tween<double>(begin: 1.0, end: 0.35).animate(_controller),
        child: Container(
          padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 5),
          decoration: BoxDecoration(
            color: const Color(0xFFE6F7EC),
            border: Border.all(color: const Color(0xFF12924A)),
            borderRadius: BorderRadius.circular(99),
          ),
          child: const Row(
            mainAxisSize: MainAxisSize.min,
            children: <Widget>[
              Icon(Icons.circle, size: 9, color: Color(0xFF22C55E)),
              SizedBox(width: 6),
              Text(
                'EN DIRECT',
                style: TextStyle(
                  color: Color(0xFF0D6B37),
                  fontSize: 10,
                  fontWeight: FontWeight.bold,
                ),
              ),
            ],
          ),
        ),
      );
}
