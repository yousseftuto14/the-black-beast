import 'dart:convert';

/// Libellé de maintenance de la source de vérité (jamais le nom du profil).
const String kDefaultMaintenanceMessage = 'The Golden Beast est en maintenance';

/// Note normalisée du manifeste contrôlé par le propriétaire.
const String kMaintenanceNote = 'controle via espace developpeur';

const Object _unset = Object();

/// Provenance d'un état de maintenance (affichée telle quelle, sans invention).
enum MaintenanceSource {
  /// Manifest GitHub fraîchement récupéré.
  remote,

  /// Dernier état connu en cache, réseau indisponible.
  cache,

  /// Surcharge locale posée par le propriétaire sur cet appareil.
  localOverride,

  /// Aucune donnée fiable : état sain par défaut, non vérifié.
  defaultState,
}

/// État de maintenance complet (contrôle distant + override local du propriétaire).
///
/// Schéma public (`data/maintenance.json`, manifeste GitHub) :
/// `enabled`, `message`, `started_at` (secondes epoch, 0 = aucun), `full`,
/// `owner_bypass`, `note`.
///
/// Le libellé est toujours normalisé : le nom du profil ne peut jamais
/// apparaître dans le message affiché aux membres, même si un manifeste
/// distant ou une saisie locale le contient.
class MaintenanceState {
  const MaintenanceState({
    this.enabled = false,
    this.message = kDefaultMaintenanceMessage,
    this.startedAt,
    this.full = false,
    this.ownerBypass = true,
    this.note = kMaintenanceNote,
  });

  final bool enabled;
  final String message;
  final DateTime? startedAt;

  /// Conservé pour compatibilité avec le contrat web historique. En Flutter,
  /// un membre est verrouillé dès que [enabled] est vrai, même si `full` vaut
  /// false : `full` ne change que l'intensité d'affichage, pas la décision.
  final bool full;

  /// Quand vrai (défaut), le propriétaire n'est jamais verrouillé.
  final bool ownerBypass;
  final String note;

  static const String defaultMessage = kDefaultMaintenanceMessage;

  /// Remplace toute occurrence du nom du profil par la marque, sans jamais
  /// laisser un libellé vide. Utilisé à l'entrée (remote et saisie locale).
  static String safeMessage(String? raw) {
    final trimmed = (raw ?? '').trim();
    if (trimmed.isEmpty) return defaultMessage;
    final replaced = trimmed.replaceAll(
      RegExp('youssef', caseSensitive: false),
      'The Golden Beast',
    );
    final collapsed = replaced.replaceAll(RegExp(r'\s+'), ' ').trim();
    return collapsed.isEmpty ? defaultMessage : collapsed;
  }

  static bool _asBool(Object? value, {bool orElse = false}) {
    if (value is bool) return value;
    if (value is num) return value != 0;
    if (value is String) {
      final lower = value.toLowerCase();
      if (lower == 'true' || value == '1') return true;
      if (lower == 'false' || value == '0') return false;
    }
    return orElse;
  }

  /// Accepte le schéma owner-controlled et l'ancien schéma `maintenance`.
  factory MaintenanceState.fromJson(Map<String, dynamic> json) {
    final rawStarted = json['started_at'] ?? json['startedAt'];
    DateTime? started;
    if (rawStarted is num) {
      final seconds = rawStarted.toDouble();
      if (seconds > 0) {
        started = DateTime.fromMillisecondsSinceEpoch((seconds * 1000).round());
      }
    } else if (rawStarted is String) {
      started = DateTime.tryParse(rawStarted);
    }

    return MaintenanceState(
      enabled: _asBool(json['enabled'] ?? json['maintenance']),
      message: safeMessage(
        (json['message'] ?? json['maintenanceMessage'])?.toString(),
      ),
      startedAt: started,
      full: _asBool(json['full']),
      ownerBypass: json.containsKey('owner_bypass') || json.containsKey('ownerBypass')
          ? _asBool(json['owner_bypass'] ?? json['ownerBypass'], orElse: true)
          : true,
      note: (json['note'] ?? kMaintenanceNote).toString(),
    );
  }

  /// `started_at` est exprimé en secondes epoch (0 = jamais démarré).
  int get startedAtSeconds => startedAt == null
      ? 0
      : (startedAt!.millisecondsSinceEpoch / 1000).round();

  Map<String, dynamic> toJson() => <String, dynamic>{
        'enabled': enabled,
        'message': safeMessage(message),
        'started_at': startedAtSeconds,
        'full': full,
        'owner_bypass': ownerBypass,
        'note': note.trim().isEmpty ? kMaintenanceNote : note,
      };

  /// Snippet prêt à publier dans le manifeste GitHub (copié par le propriétaire).
  String toJsonString() => const JsonEncoder.withIndent('  ').convert(toJson());

  MaintenanceState copyWith({
    bool? enabled,
    String? message,
    Object? startedAt = _unset,
    bool? full,
    bool? ownerBypass,
    String? note,
  }) {
    return MaintenanceState(
      enabled: enabled ?? this.enabled,
      message: message ?? this.message,
      startedAt: identical(startedAt, _unset)
          ? this.startedAt
          : startedAt as DateTime?,
      full: full ?? this.full,
      ownerBypass: ownerBypass ?? this.ownerBypass,
      note: note ?? this.note,
    );
  }

  /// Décision de verrouillage, mondiale et non déduite du profil.
  ///
  /// `isOwner` est fourni par le parent (écran de profil / app.dart) :
  /// - propriétaire + `ownerBypass` -> accès intégral, jamais verrouillé ;
  /// - tout autre utilisateur -> verrouillé dès que [enabled] est vrai.
  bool shouldLock({required bool isOwner}) {
    if (!enabled) return false;
    if (isOwner && ownerBypass) return false;
    return true;
  }
}

/// État observable avec provenance honnête (jamais un faux « à jour »).
class MaintenanceSnapshot {
  const MaintenanceSnapshot({
    required this.state,
    required this.source,
    this.fetchedAt,
    this.errorMessage,
  });

  final MaintenanceState state;
  final MaintenanceSource source;
  final DateTime? fetchedAt;

  /// Raison exacte d'un repli hors ligne / manifeste illisible, si présente.
  final String? errorMessage;

  bool get isFresh =>
      source == MaintenanceSource.remote ||
      source == MaintenanceSource.localOverride;

  bool get isOfflineFallback =>
      source == MaintenanceSource.cache ||
      source == MaintenanceSource.defaultState;

  String get sourceLabel => switch (source) {
        MaintenanceSource.remote => 'Manifeste GitHub (vérifié)',
        MaintenanceSource.cache => 'Dernier état connu (hors ligne)',
        MaintenanceSource.localOverride => 'Override local du propriétaire',
        MaintenanceSource.defaultState => 'État par défaut (non vérifié)',
      };

  MaintenanceSnapshot copyWith({
    MaintenanceState? state,
    MaintenanceSource? source,
    Object? fetchedAt = _unset,
    Object? errorMessage = _unset,
  }) {
    return MaintenanceSnapshot(
      state: state ?? this.state,
      source: source ?? this.source,
      fetchedAt: identical(fetchedAt, _unset)
          ? this.fetchedAt
          : fetchedAt as DateTime?,
      errorMessage: identical(errorMessage, _unset)
          ? this.errorMessage
          : errorMessage as String?,
    );
  }
}
