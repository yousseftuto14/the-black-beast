/// Modèle local (offline-first) d'un match d'arène / de tournoi « en direct ».
///
/// Aucune dépendance réseau, aucun Render, aucune écriture serveur : l'état est
/// simulé sur l'appareil et peut être sérialisé puis restauré par l'application.
/// Les libellés affichés sont en français, conformément à l'identité de la bête dorée.

/// Cycle de vie d'un match local.
///
/// waiting  → forming  → live → finished
///     └──────────────────────────→ closed
library;
enum LiveMatchStatus { waiting, forming, live, finished, closed }

extension LiveMatchStatusLabel on LiveMatchStatus {
  /// Libellé utilisateur, jamais un code technique.
  String get label => switch (this) {
        LiveMatchStatus.waiting => 'En attente',
        LiveMatchStatus.forming => 'Inscriptions',
        LiveMatchStatus.live => 'En direct',
        LiveMatchStatus.finished => 'Terminé',
        LiveMatchStatus.closed => 'Fermé',
      };

  bool get isLive => this == LiveMatchStatus.live;
  bool get isTerminal => this == LiveMatchStatus.finished || this == LiveMatchStatus.closed;
}

/// État d'une case : libre, choisie, puis verrouillée (« prête »).
enum LiveCellStatus { free, chosen, locked }

extension LiveCellStatusLabel on LiveCellStatus {
  String get label => switch (this) {
        LiveCellStatus.free => 'libre',
        LiveCellStatus.chosen => 'en attente',
        LiveCellStatus.locked => '✓ prêt',
      };

  bool get isFree => this == LiveCellStatus.free;
  bool get isLocked => this == LiveCellStatus.locked;
}

/// Lecture tolérante d'un statut sérialisé (valeur inconnue → en attente).
LiveMatchStatus liveStatusFromName(String? name) => LiveMatchStatus.values.firstWhere(
      (status) => status.name == name,
      orElse: () => LiveMatchStatus.waiting,
    );

/// Lecture tolérante d'un état de case sérialisé.
LiveCellStatus liveCellStatusFromName(String? name) => LiveCellStatus.values.firstWhere(
      (status) => status.name == name,
      orElse: () => LiveCellStatus.free,
    );

DateTime? _readDate(Object? value) =>
    value == null ? null : DateTime.tryParse(value.toString());

/// Libellé français d'un tour du tableau, repris de la WebView historique.
String liveRoundLabel(String key) => switch (key) {
      'qualifications' => 'Qualifications',
      'quart' => 'Quarts de finale',
      'demi' => 'Demi-finales',
      'finale' => 'Finale 👑',
      _ => key,
    };

/// Une case du tableau (8 cases par arène, numérotées de 1 à 8).
class LiveCell {
  const LiveCell({
    required this.index,
    this.participant,
    this.status = LiveCellStatus.free,
    this.lockedAt,
  });

  final int index;
  final String? participant;
  final LiveCellStatus status;
  final DateTime? lockedAt;

  bool get isFree => status.isFree;
  bool get isLocked => status.isLocked;

  LiveCell copyWith({
    String? participant,
    bool clearParticipant = false,
    LiveCellStatus? status,
    DateTime? lockedAt,
    bool clearLockedAt = false,
  }) {
    return LiveCell(
      index: index,
      participant: clearParticipant ? null : (participant ?? this.participant),
      status: status ?? this.status,
      lockedAt: clearLockedAt ? null : (lockedAt ?? this.lockedAt),
    );
  }

  Map<String, dynamic> toJson() => <String, dynamic>{
        'index': index,
        'participant': participant,
        'status': status.name,
        'lockedAt': lockedAt?.toIso8601String(),
      };

  factory LiveCell.fromJson(Map<String, dynamic> json) => LiveCell(
        index: (json['index'] as num?)?.toInt() ?? 1,
        participant: json['participant'] as String?,
        status: liveCellStatusFromName(json['status'] as String?),
        lockedAt: _readDate(json['lockedAt']),
      );
}

/// Inscription locale : pseudo (éventuellement un partenaire en 2v2) et date.
class LiveParticipant {
  const LiveParticipant({
    required this.nick,
    required this.joinedAt,
    this.partner,
  });

  final String nick;
  final DateTime joinedAt;
  final String? partner;

  Map<String, dynamic> toJson() => <String, dynamic>{
        'nick': nick,
        'joinedAt': joinedAt.toIso8601String(),
        'partner': partner,
      };

  factory LiveParticipant.fromJson(Map<String, dynamic> json) => LiveParticipant(
        nick: (json['nick'] as String?) ?? '',
        joinedAt: _readDate(json['joinedAt']) ?? DateTime.fromMillisecondsSinceEpoch(0),
        partner: json['partner'] as String?,
      );
}

/// Match local : identifiant, arène, cases, créateur, statut, participants,
/// résultats de tours et horodatages.
class LiveMatch {
  const LiveMatch({
    required this.id,
    required this.arena,
    required this.mode,
    required this.capacity,
    required this.cells,
    required this.owner,
    required this.status,
    required this.participants,
    required this.createdAt,
    required this.updatedAt,
    this.results = const <String, String>{},
    this.winner,
    this.startedAt,
    this.closedAt,
  });

  final String id;
  final String arena;
  final String mode;
  final int capacity;
  final List<LiveCell> cells;
  final String owner;
  final LiveMatchStatus status;
  final List<LiveParticipant> participants;
  final Map<String, String> results;
  final String? winner;
  final DateTime createdAt;
  final DateTime updatedAt;
  final DateTime? startedAt;
  final DateTime? closedAt;

  bool get isLive => status.isLive;
  bool get isFull => participants.length >= capacity;
  int get lockedCount => cells.where((cell) => cell.isLocked).length;
  int get occupiedCount => cells.where((cell) => !cell.isFree).length;
  bool get allCellsLocked => capacity > 0 && lockedCount >= capacity;

  /// Case occupée par un pseudo (comparaison insensible à la casse).
  LiveCell? cellOf(String nick) {
    final clean = nick.trim().toLowerCase();
    if (clean.isEmpty) return null;
    for (final cell in cells) {
      if (cell.participant?.toLowerCase() == clean) return cell;
    }
    return null;
  }

  /// Cases initiales, toutes libres.
  static List<LiveCell> makeCells(int capacity) => List<LiveCell>.unmodifiable(
        List<LiveCell>.generate(
          capacity < 1 ? 1 : capacity,
          (index) => LiveCell(index: index + 1),
        ),
      );

  LiveMatch copyWith({
    String? arena,
    String? mode,
    int? capacity,
    List<LiveCell>? cells,
    String? owner,
    LiveMatchStatus? status,
    List<LiveParticipant>? participants,
    Map<String, String>? results,
    String? winner,
    bool clearWinner = false,
    DateTime? createdAt,
    DateTime? updatedAt,
    DateTime? startedAt,
    bool clearStartedAt = false,
    DateTime? closedAt,
    bool clearClosedAt = false,
  }) {
    return LiveMatch(
      id: id,
      arena: arena ?? this.arena,
      mode: mode ?? this.mode,
      capacity: capacity ?? this.capacity,
      cells: cells == null ? this.cells : List<LiveCell>.unmodifiable(cells),
      owner: owner ?? this.owner,
      status: status ?? this.status,
      participants: participants == null
          ? this.participants
          : List<LiveParticipant>.unmodifiable(participants),
      results: results == null
          ? this.results
          : Map<String, String>.unmodifiable(results),
      winner: clearWinner ? null : (winner ?? this.winner),
      createdAt: createdAt ?? this.createdAt,
      updatedAt: updatedAt ?? this.updatedAt,
      startedAt: clearStartedAt ? null : (startedAt ?? this.startedAt),
      closedAt: clearClosedAt ? null : (closedAt ?? this.closedAt),
    );
  }

  Map<String, dynamic> toJson() => <String, dynamic>{
        'id': id,
        'arena': arena,
        'mode': mode,
        'capacity': capacity,
        'cells': cells.map((cell) => cell.toJson()).toList(growable: false),
        'owner': owner,
        'status': status.name,
        'participants': participants.map((p) => p.toJson()).toList(growable: false),
        'results': Map<String, String>.from(results),
        'winner': winner,
        'createdAt': createdAt.toIso8601String(),
        'updatedAt': updatedAt.toIso8601String(),
        'startedAt': startedAt?.toIso8601String(),
        'closedAt': closedAt?.toIso8601String(),
      };

  factory LiveMatch.fromJson(Map<String, dynamic> json) {
    final capacity = (json['capacity'] as num?)?.toInt() ?? 8;
    final rawCells = json['cells'] as List<dynamic>?;
    final rawParticipants = json['participants'] as List<dynamic>?;
    final rawResults = json['results'] as Map<dynamic, dynamic>?;
    return LiveMatch(
      id: (json['id'] as String?) ?? '',
      arena: (json['arena'] as String?) ?? 'Arène locale',
      mode: (json['mode'] as String?) ?? '1v1',
      capacity: capacity,
      cells: rawCells == null
          ? makeCells(capacity)
          : List<LiveCell>.unmodifiable(
              rawCells
                  .whereType<Map<String, dynamic>>()
                  .map(LiveCell.fromJson)
                  .toList(),
            ),
      owner: (json['owner'] as String?) ?? 'Moi',
      status: liveStatusFromName(json['status'] as String?),
      participants: rawParticipants == null
          ? const <LiveParticipant>[]
          : List<LiveParticipant>.unmodifiable(
              rawParticipants
                  .whereType<Map<String, dynamic>>()
                  .map(LiveParticipant.fromJson)
                  .toList(),
            ),
      results: rawResults == null
          ? const <String, String>{}
          : Map<String, String>.unmodifiable(
              rawResults.map(
                (dynamic key, dynamic value) => MapEntry<String, String>(
                  key.toString(),
                  value.toString(),
                ),
              ),
            ),
      winner: json['winner'] as String?,
      createdAt: _readDate(json['createdAt']) ?? DateTime.fromMillisecondsSinceEpoch(0),
      updatedAt: _readDate(json['updatedAt']) ?? DateTime.fromMillisecondsSinceEpoch(0),
      startedAt: _readDate(json['startedAt']),
      closedAt: _readDate(json['closedAt']),
    );
  }
}
