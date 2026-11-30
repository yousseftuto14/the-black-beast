import 'package:flutter/foundation.dart';

import '../models/live_match.dart';

/// Erreur métier affichée telle quelle à l'utilisateur (en français).
class LiveMatchException implements Exception {
  const LiveMatchException(this.message);

  final String message;

  @override
  String toString() => 'LiveMatchException : $message';
}

/// Machine à états locale, entièrement hors ligne.
///
/// transitions :
///   create → waiting
///   join (case choisie) → forming
///   lockCell → forming, puis live dès que toutes les cases sont prêtes
///   expel / clear → retour immédiat à waiting ou forming
///   recordResult (finale) → finished  ·  close → closed
///
/// Les mises à jour sont exposées via [matches] (ValueNotifier) ; chaque passage
/// à l'état `live` incrémente [liveFlashRevision] et renseigne
/// [lastLiveMatchId] pour déclencher le clignotement vert dans les écrans.
class LiveMatchService {
  LiveMatchService({
    List<LiveMatch>? initial,
    DateTime Function()? now,
  })  : _now = now ?? DateTime.now,
        matches = ValueNotifier<List<LiveMatch>>(
          List<LiveMatch>.unmodifiable(initial ?? const <LiveMatch>[]),
        ),
        lastLiveMatchId = ValueNotifier<String?>(null),
        liveFlashRevision = ValueNotifier<int>(0);

  /// Instance partagée : les écrans Arènes et Tournois voient le même état
  /// même s'ils sont câblés séparément dans `app.dart`.
  static final LiveMatchService instance = LiveMatchService();

  final DateTime Function() _now;

  final ValueNotifier<List<LiveMatch>> matches;
  final ValueNotifier<String?> lastLiveMatchId;
  final ValueNotifier<int> liveFlashRevision;

  List<LiveMatch> get snapshot => List<LiveMatch>.unmodifiable(matches.value);

  LiveMatch? find(String id) {
    for (final match in matches.value) {
      if (match.id == id) return match;
    }
    return null;
  }

  /// Restauration d'une simulation locale (aucun plugin requis).
  factory LiveMatchService.fromSnapshot(
    List<Map<String, dynamic>> snapshot, {
    DateTime Function()? now,
  }) =>
      LiveMatchService(
        initial: snapshot.map(LiveMatch.fromJson).toList(growable: false),
        now: now,
      );

  List<Map<String, dynamic>> toSnapshot() => matches.value
      .map((match) => match.toJson())
      .toList(growable: false);

  void dispose() {
    matches.dispose();
    lastLiveMatchId.dispose();
    liveFlashRevision.dispose();
  }

  /// Création d'une arène par un membre (pas d'outil développeur).
  LiveMatch createMatch({
    required String arena,
    required String owner,
    String mode = '1v1',
    int capacity = 8,
  }) {
    final name = arena.trim();
    final creator = owner.trim();
    if (name.isEmpty) {
      throw const LiveMatchException('Indiquez un nom d’arène.');
    }
    if (creator.isEmpty) {
      throw const LiveMatchException('Indiquez votre pseudo avant de créer.');
    }
    if (capacity < 2 || capacity > 8) {
      throw const LiveMatchException('Une arène accepte de 2 à 8 joueurs.');
    }
    final now = _now();
    final match = LiveMatch(
      id: 'arena-${now.microsecondsSinceEpoch}',
      arena: name,
      mode: mode.trim().isEmpty ? '1v1' : mode.trim(),
      capacity: capacity,
      cells: LiveMatch.makeCells(capacity),
      owner: creator,
      status: LiveMatchStatus.waiting,
      participants: const <LiveParticipant>[],
      createdAt: now,
      updatedAt: now,
    );
    matches.value = List<LiveMatch>.unmodifiable(<LiveMatch>[
      ...matches.value,
      match,
    ]);
    return match;
  }

  /// Rejoint une arène et choisit une case (la première libre par défaut).
  LiveMatch joinMatch(
    String matchId,
    String nick, {
    int? cellIndex,
    String? partner,
  }) {
    final cleanNick = _requireNick(nick);
    final current = _requireMatch(matchId);
    if (current.status.isTerminal) {
      throw const LiveMatchException('Cette arène est terminée ou fermée.');
    }
    if (current.participants.any((p) => _same(p.nick, cleanNick))) {
      throw const LiveMatchException('Vous êtes déjà inscrit dans cette arène.');
    }
    if (current.isFull) {
      throw const LiveMatchException('Toutes les cases sont occupées.');
    }
    final index = cellIndex ?? _firstFreeCell(current);
    if (index < 1 || index > current.capacity) {
      throw const LiveMatchException('Numéro de case invalide.');
    }
    if (!current.cells[index - 1].isFree) {
      throw const LiveMatchException('Cette case est déjà occupée.');
    }
    final partnerClean = partner?.trim();
    return _mutate(matchId, (match, at) {
      final cells = match.cells.toList();
      cells[index - 1] = cells[index - 1].copyWith(
        status: LiveCellStatus.chosen,
        participant: cleanNick,
      );
      return match.copyWith(
        cells: cells,
        participants: <LiveParticipant>[
          ...match.participants,
          LiveParticipant(
            nick: cleanNick,
            joinedAt: at,
            partner: (partnerClean == null || partnerClean.isEmpty)
                ? null
                : partnerClean,
          ),
        ],
        status: match.status == LiveMatchStatus.waiting
            ? LiveMatchStatus.forming
            : match.status,
        updatedAt: at,
      );
    });
  }

  /// Verrouille sa place. Dès que les 8 cases sont prêtes, le combat démarre :
  /// l'arène passe en `live` et le signal de clignotement vert est émis.
  LiveMatch lockCell(String matchId, String nick) {
    final cleanNick = _requireNick(nick);
    final current = _requireMatch(matchId);
    if (current.status.isTerminal) {
      throw const LiveMatchException('Cette arène est terminée ou fermée.');
    }
    final cell = current.cellOf(cleanNick);
    if (cell == null) {
      throw const LiveMatchException('Vous n’avez pas de place dans cette arène.');
    }
    if (cell.isLocked) {
      throw const LiveMatchException('Votre place est déjà verrouillée.');
    }
    final next = _mutate(matchId, (match, now) {
      final cells = match.cells.toList();
      cells[cell.index - 1] = cell.copyWith(
        status: LiveCellStatus.locked,
        lockedAt: now,
      );
      final allLocked = cells.every((item) => item.isLocked);
      return match.copyWith(
        cells: cells,
        status: allLocked ? LiveMatchStatus.live : LiveMatchStatus.forming,
        startedAt: allLocked ? now : match.startedAt,
        updatedAt: now,
      );
    });
    _flashIfNowLive(current, next);
    return next;
  }

  /// Expulsion immédiate : libère la case et retire l'inscription.
  /// Seul le créateur peut expulser un autre joueur ; chacun peut se retirer.
  LiveMatch expel(
    String matchId,
    String nick, {
    required String operator,
  }) {
    final cleanNick = _requireNick(nick);
    final cleanOperator = _requireNick(operator);
    final current = _requireMatch(matchId);
    if (current.status.isTerminal) {
      throw const LiveMatchException('Cette arène est terminée ou fermée.');
    }
    if (!_same(current.owner, cleanOperator) &&
        !_same(cleanOperator, cleanNick)) {
      throw const LiveMatchException('Seul le créateur peut expulser un joueur.');
    }
    if (current.cellOf(cleanNick) == null) {
      throw const LiveMatchException('Ce joueur n’est pas inscrit.');
    }
    return _mutate(matchId, (match, now) {
      final cells = match.cells.toList();
      final cell = match.cellOf(cleanNick);
      if (cell != null) {
        cells[cell.index - 1] = cell.copyWith(
          status: LiveCellStatus.free,
          participant: null,
          clearParticipant: true,
          lockedAt: null,
          clearLockedAt: true,
        );
      }
      final participants = match.participants
          .where((p) => !_same(p.nick, cleanNick))
          .toList(growable: false);
      final wasLive = match.status == LiveMatchStatus.live;
      final nextStatus = participants.isEmpty
          ? LiveMatchStatus.waiting
          : wasLive
              ? LiveMatchStatus.forming
              : match.status;
      return match.copyWith(
        cells: cells,
        participants: participants,
        status: nextStatus,
        startedAt: wasLive ? null : match.startedAt,
        clearStartedAt: wasLive,
        updatedAt: now,
      );
    });
  }

  /// Remise à zéro immédiate des cases, inscriptions et résultats d'une arène.
  /// Action du créateur, jamais un outil développeur.
  LiveMatch clearMatch(String matchId, {required String operator}) {
    final current = _requireMatch(matchId);
    _requireOwner(current, operator);
    if (current.status == LiveMatchStatus.closed) {
      throw const LiveMatchException('Cette arène est fermée.');
    }
    return _mutate(matchId, (match, now) => match.copyWith(
          cells: LiveMatch.makeCells(match.capacity),
          participants: const <LiveParticipant>[],
          results: const <String, String>{},
          status: LiveMatchStatus.waiting,
          clearWinner: true,
          startedAt: null,
          clearStartedAt: true,
          updatedAt: now,
        ));
  }

  /// Fermeture définitive de l'arène (conservée dans l'historique local).
  LiveMatch closeMatch(String matchId, {required String operator}) {
    final current = _requireMatch(matchId);
    _requireOwner(current, operator);
    return _mutate(matchId, (match, now) => match.copyWith(
          status: LiveMatchStatus.closed,
          closedAt: now,
          updatedAt: now,
        ));
  }

  /// Enregistre le gagnant d'un tour ; un résultat en finale décerne la couronne.
  LiveMatch recordResult(
    String matchId,
    String round,
    String winner, {
    required String operator,
  }) {
    final current = _requireMatch(matchId);
    _requireOwner(current, operator);
    if (current.status == LiveMatchStatus.closed) {
      throw const LiveMatchException('Cette arène est fermée.');
    }
    final key = round.trim().toLowerCase();
    if (key != 'quart' && key != 'demi' && key != 'finale') {
      throw const LiveMatchException('Choisissez un tour valide.');
    }
    final cleanWinner = _requireNick(winner);
    if (!current.participants.any((p) => _same(p.nick, cleanWinner))) {
      throw const LiveMatchException('Le gagnant doit être inscrit à l’arène.');
    }
    final isFinal = key == 'finale';
    return _mutate(matchId, (match, now) {
      final results = <String, String>{...match.results, key: cleanWinner};
      return match.copyWith(
        results: results,
        winner: isFinal ? cleanWinner : match.winner,
        status: isFinal ? LiveMatchStatus.finished : match.status,
        updatedAt: now,
      );
    });
  }

  // ---------- Internes ----------

  LiveMatch _requireMatch(String id) {
    final match = find(id);
    if (match == null) {
      throw const LiveMatchException('Arène introuvable.');
    }
    return match;
  }

  String _requireNick(String value) {
    final clean = value.trim();
    if (clean.isEmpty) {
      throw const LiveMatchException('Entrez un pseudo.');
    }
    return clean;
  }

  bool _same(String a, String b) => a.trim().toLowerCase() == b.trim().toLowerCase();

  void _requireOwner(LiveMatch match, String operator) {
    if (!_same(match.owner, _requireNick(operator))) {
      throw const LiveMatchException('Action réservée au créateur de l’arène.');
    }
  }

  int _firstFreeCell(LiveMatch match) {
    for (final cell in match.cells) {
      if (cell.isFree) return cell.index;
    }
    throw const LiveMatchException('Aucune case libre.');
  }

  LiveMatch _mutate(
    String id,
    LiveMatch Function(LiveMatch current, DateTime now) build,
  ) {
    final next = build(_requireMatch(id), _now());
    matches.value = List<LiveMatch>.unmodifiable(
      matches.value.map((match) => match.id == id ? next : match),
    );
    return next;
  }

  void _flashIfNowLive(LiveMatch before, LiveMatch after) {
    if (!before.status.isLive && after.status.isLive) {
      lastLiveMatchId.value = after.id;
      liveFlashRevision.value = liveFlashRevision.value + 1;
    }
  }
}
