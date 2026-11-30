import 'package:flutter/material.dart';

import '../models/live_match.dart';
import '../services/live_match_service.dart';
import '../theme/app_theme.dart';

/// Écran membre : liste des arènes locales, grille de 8 cases, choix et
/// verrouillage. Aucun outil développeur, aucun appel réseau.
class ArenasScreen extends StatefulWidget {
  ArenasScreen({super.key, LiveMatchService? service})
      : service = service ?? LiveMatchService.instance;

  /// Route suggérée pour le câblage dans `app.dart`.
  static const String routeName = '/arenas';

  final LiveMatchService service;

  @override
  State<ArenasScreen> createState() => _ArenasScreenState();
}

class _ArenasScreenState extends State<ArenasScreen> with TickerProviderStateMixin {
  final TextEditingController _nickController = TextEditingController();
  final TextEditingController _arenaController = TextEditingController();
  String _mode = '1v1';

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
    _arenaController.dispose();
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
      appBar: AppBar(title: const Text('Arènes')),
      body: SafeArea(
        child: ValueListenableBuilder<List<LiveMatch>>(
          valueListenable: widget.service.matches,
          builder: (context, matches, _) {
            final active = matches
                .where((match) => match.status != LiveMatchStatus.closed)
                .toList(growable: false);
            return ListView(
              padding: const EdgeInsets.all(16),
              children: <Widget>[
                const Text(
                  'Simulation locale, hors ligne : 8 cases, verrouillez votre place. '
                  'Le combat démarre dès que toutes les cases sont prêtes.',
                  style: TextStyle(fontSize: 13, color: Color(0xFF6B5B3A)),
                ),
                const SizedBox(height: 12),
                _createCard(),
                const SizedBox(height: 18),
                Text(
                  'Arènes locales (${active.length})',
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
                        'Aucune arène pour le moment. Créez la vôtre avec le formulaire ci-dessus.',
                        textAlign: TextAlign.center,
                      ),
                    ),
                  ),
                ...active.map((match) => _matchCard(context, match)),
              ],
            );
          },
        ),
      ),
    );
  }

  Widget _createCard() {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(14),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: <Widget>[
            TextField(
              controller: _nickController,
              onChanged: (_) => setState(() {}),
              decoration: const InputDecoration(
                labelText: 'Votre pseudo',
                prefixIcon: Icon(Icons.person_outline),
                border: OutlineInputBorder(),
              ),
            ),
            const SizedBox(height: 10),
            TextField(
              controller: _arenaController,
              decoration: const InputDecoration(
                labelText: 'Nom de l’arène',
                prefixIcon: Icon(Icons.shield_outlined),
                border: OutlineInputBorder(),
              ),
            ),
            const SizedBox(height: 10),
            DropdownButtonFormField<String>(
              value: _mode,
              decoration: const InputDecoration(
                labelText: 'Mode',
                border: OutlineInputBorder(),
              ),
              items: const <DropdownMenuItem<String>>[
                DropdownMenuItem<String>(value: '1v1', child: Text('1 contre 1')),
                DropdownMenuItem<String>(value: '2v2', child: Text('2 contre 2')),
              ],
              onChanged: (value) => setState(() => _mode = value ?? '1v1'),
            ),
            const SizedBox(height: 12),
            FilledButton.icon(
              onPressed: () => _run(
                () {
                  widget.service.createMatch(
                    arena: _arenaController.text,
                    owner: _nick,
                    mode: _mode,
                  );
                  _arenaController.clear();
                },
                'Arène créée localement.',
              ),
              icon: const Icon(Icons.add),
              label: const Text('Créer une arène'),
            ),
          ],
        ),
      ),
    );
  }

  Widget _matchCard(BuildContext context, LiveMatch match) {
    return AnimatedBuilder(
      animation: _flashAnimation,
      builder: (context, _) {
        // Lecture à chaque tick, sinon la valeur resterait figée.
        final flash = match.id == _flashMatchId ? _flashAnimation.value : 0.0;
        return Card(
          color: Color.lerp(
            Theme.of(context).cardColor,
            const Color(0xFFBFF0CF),
            flash,
          ),
          margin: const EdgeInsets.only(bottom: 12),
          child: Padding(
            padding: const EdgeInsets.all(14),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: <Widget>[
                Row(
                  children: <Widget>[
                    const Icon(Icons.shield, color: AppTheme.gold),
                    const SizedBox(width: 8),
                    Expanded(
                      child: Text(
                        match.arena,
                        style: const TextStyle(
                          fontWeight: FontWeight.bold,
                          fontSize: 16,
                        ),
                      ),
                    ),
                    _StatusBadge(status: match.status),
                  ],
                ),
                if (match.isLive) const _LivePulse(),
                const SizedBox(height: 8),
                Wrap(
                  spacing: 6,
                  runSpacing: 6,
                  children: <Widget>[
                    _Pill(label: match.mode),
                    _Pill(
                      label: '${match.occupiedCount}/${match.capacity} inscrits',
                    ),
                    _Pill(label: '${match.lockedCount} prêt(s)'),
                    if (match.winner != null)
                      _Pill(label: '👑 ${match.winner}', gold: true),
                  ],
                ),
                const SizedBox(height: 10),
                GridView.count(
                  crossAxisCount: 4,
                  shrinkWrap: true,
                  physics: const NeverScrollableScrollPhysics(),
                  mainAxisSpacing: 6,
                  crossAxisSpacing: 6,
                  childAspectRatio: 1.15,
                  children: [
                    for (final cell in match.cells)
                      _Cell(
                        match: match,
                        cell: cell,
                        nick: _nick,
                        onTap: _cellTap(match, cell),
                      ),
                  ],
                ),
                const SizedBox(height: 10),
                Wrap(
                  spacing: 8,
                  runSpacing: 8,
                  children: <Widget>[
                    OutlinedButton.icon(
                      onPressed: () => _run(
                        () => widget.service.joinMatch(match.id, _nick),
                        'Place choisie dans l’arène.',
                      ),
                      icon: const Icon(Icons.add_task_outlined),
                      label: const Text('Rejoindre'),
                    ),
                    FilledButton.icon(
                      onPressed: () => _run(
                        () => widget.service.lockCell(match.id, _nick),
                        'Place verrouillée.',
                      ),
                      icon: const Icon(Icons.lock_outline),
                      label: const Text('Verrouiller ma place'),
                    ),
                    OutlinedButton.icon(
                      onPressed: () => _run(
                        () => widget.service.expel(
                          match.id,
                          _nick,
                          operator: _nick,
                        ),
                        'Vous avez quitté l’arène.',
                      ),
                      icon: const Icon(Icons.exit_to_app),
                      label: const Text('Quitter'),
                    ),
                  ],
                ),
                if (_isOwner(match)) ...<Widget>[
                  const SizedBox(height: 8),
                  const Divider(height: 1),
                  const SizedBox(height: 6),
                  Wrap(
                    spacing: 8,
                    runSpacing: 8,
                    children: <Widget>[
                      OutlinedButton.icon(
                        onPressed: () => _run(
                          () => widget.service.clearMatch(
                            match.id,
                            operator: _nick,
                          ),
                          'Arène réinitialisée.',
                        ),
                        icon: const Icon(Icons.restart_alt),
                        label: const Text('Réinitialiser'),
                      ),
                      OutlinedButton.icon(
                        onPressed: () => _run(
                          () => widget.service.closeMatch(
                            match.id,
                            operator: _nick,
                          ),
                          'Arène fermée.',
                        ),
                        icon: const Icon(Icons.lock),
                        label: const Text('Fermer l’arène'),
                      ),
                    ],
                  ),
                ],
              ],
            ),
          ),
        );
      },
    );
  }

  bool _isOwner(LiveMatch match) =>
      _nick.isNotEmpty && match.owner.toLowerCase() == _nick.toLowerCase();

  VoidCallback? _cellTap(LiveMatch match, LiveCell cell) {
    if (match.status.isTerminal) return null;
    if (cell.isFree && !match.isFull) {
      return () => _run(
            () => widget.service.joinMatch(
              match.id,
              _nick,
              cellIndex: cell.index,
            ),
            'Case ${cell.index} choisie.',
          );
    }
    if (!cell.isLocked && cell.participant != null && _same(cell.participant!, _nick)) {
      return () => _run(
            () => widget.service.lockCell(match.id, _nick),
            'Case verrouillée.',
          );
    }
    return null;
  }

  bool _same(String a, String b) => a.trim().toLowerCase() == b.trim().toLowerCase();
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

/// Point vert clignotant + libellé « combat en direct », équivalent du
/// `.combat-dot` / `@keyframes combatBlink` de la WebView historique.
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
          margin: const EdgeInsets.only(top: 8),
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
                'COMBAT EN DIRECT',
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

class _Cell extends StatelessWidget {
  const _Cell({
    required this.match,
    required this.cell,
    required this.nick,
    required this.onTap,
  });

  final LiveMatch match;
  final LiveCell cell;
  final String nick;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    final isLocked = cell.isLocked;
    final isChosen = cell.status == LiveCellStatus.chosen;
    final isMine = nick.isNotEmpty &&
        cell.participant != null &&
        cell.participant!.toLowerCase() == nick.toLowerCase();
    return Tooltip(
      message: isLocked
          ? 'Case prête'
          : isChosen
              ? 'Place choisie — touchez pour verrouiller'
              : match.isFull
                  ? 'Arène complète'
                  : 'Case libre — touchez pour la choisir',
      child: InkWell(
        onTap: onTap,
        borderRadius: BorderRadius.circular(10),
        child: AnimatedContainer(
          duration: const Duration(milliseconds: 200),
          padding: const EdgeInsets.all(6),
          decoration: BoxDecoration(
            color: isLocked
                ? const Color(0xFFE4F6E9)
                : isChosen
                    ? const Color(0xFFFFF3D6)
                    : const Color(0x66FFFFFF),
            border: Border.all(
              color: isLocked
                  ? const Color(0xFF12924A)
                  : isChosen
                      ? AppTheme.gold
                      : const Color(0xFFC9A227),
              width: isLocked ? 2 : 1.5,
            ),
            borderRadius: BorderRadius.circular(10),
          ),
          child: Column(
            mainAxisAlignment: MainAxisAlignment.center,
            children: <Widget>[
              Text(
                cell.isFree ? '?' : (cell.participant ?? ''),
                textAlign: TextAlign.center,
                maxLines: 1,
                overflow: TextOverflow.ellipsis,
                style: TextStyle(
                  fontSize: 11,
                  fontWeight: FontWeight.bold,
                  color: isLocked ? const Color(0xFF0D6B37) : AppTheme.deepGold,
                ),
              ),
              const SizedBox(height: 2),
              Text(
                isMine ? '${cell.status.label} · vous' : cell.status.label,
                style: const TextStyle(fontSize: 9, color: Color(0xFF6B5B3A)),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
