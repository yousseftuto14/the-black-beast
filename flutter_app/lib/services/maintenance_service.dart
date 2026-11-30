import 'dart:async';
import 'dart:convert';

import 'package:flutter/foundation.dart';
import 'package:http/http.dart' as http;
import 'package:shared_preferences/shared_preferences.dart';

import '../config/app_config.dart';
import '../models/maintenance_state.dart';

/// Stockage local minimal, injectable pour les tests (aucun plugin requis).
abstract class MaintenanceCache {
  Future<String?> read();
  Future<void> write(String value);
  Future<void> clear();
}

/// Cache en mémoire (tests / aperçus sans persistance).
class InMemoryMaintenanceCache implements MaintenanceCache {
  String? _value;

  @override
  Future<String?> read() async => _value;

  @override
  Future<void> write(String value) async => _value = value;

  @override
  Future<void> clear() async => _value = null;
}

/// Persistance hors ligne via `shared_preferences` (déjà dans le pubspec).
class SharedPreferencesMaintenanceCache implements MaintenanceCache {
  SharedPreferencesMaintenanceCache(this._key);

  final String _key;
  SharedPreferences? _prefs;

  Future<SharedPreferences> _load() async =>
      _prefs ??= await SharedPreferences.getInstance();

  @override
  Future<String?> read() async => (await _load()).getString(_key);

  @override
  Future<void> write(String value) async => (await _load()).setString(_key, value);

  @override
  Future<void> clear() async => (await _load()).remove(_key);
}

/// Service de maintenance offline-first, sans Render ni backend applicatif.
///
/// Plan de contrôle distant : un manifeste JSON hébergé par GitHub
/// (`raw.githubusercontent.com` ou GitHub Pages, URL configurable via
/// `--dart-define=GB_MAINTENANCE_URL=...`).
///
/// Repli honnête : si le réseau échoue, on réutilise le dernier état connu en
/// cache et on le signale comme « non vérifié ». S'il n'y a aucun cache, on
/// applique l'état sain par défaut (`enabled: false`) en indiquant qu'il n'a
/// pas pu être vérifié. On ne prétend jamais qu'une maintenance est active
/// ou inactive alors qu'on ne l'a pas constatée.
///
/// Une surcharge locale du propriétaire est appliquée en dernier sur cet
/// appareil (activation/désactivation immédiate depuis l'espace développeur).
/// Elle ne remplace pas la publication du manifeste pour les autres membres.
class MaintenanceService {
  MaintenanceService({
    http.Client? client,
    MaintenanceCache? cache,
    MaintenanceCache? overrideCache,
    String? remoteUrl,
  })  : _client = client ?? http.Client(),
        _ownsClient = client == null,
        _cache = cache ?? SharedPreferencesMaintenanceCache(_cacheKey),
        _overrideCache =
            overrideCache ?? SharedPreferencesMaintenanceCache(_overrideKey),
        _remoteUrl = remoteUrl ?? defaultRemoteUrl;

  static const String _cacheKey = 'gb_maintenance_last_known';
  static const String _overrideKey = 'gb_maintenance_owner_override';

  /// URL du manifeste GitHub. Aucune URL Render, aucun serveur applicatif.
  static const String defaultRemoteUrl = String.fromEnvironment(
    'GB_MAINTENANCE_URL',
    defaultValue:
        'https://raw.githubusercontent.com/yousseftuto14/the-black-beast/main/data/maintenance.json',
  );

  final http.Client _client;
  final bool _ownsClient;
  final MaintenanceCache _cache;
  final MaintenanceCache _overrideCache;
  final String _remoteUrl;

  final StreamController<MaintenanceSnapshot> _controller =
      StreamController<MaintenanceSnapshot>.broadcast();

  /// État courant, observable sans former de timer ni de polling.
  final ValueNotifier<MaintenanceSnapshot> state = ValueNotifier<MaintenanceSnapshot>(
    const MaintenanceSnapshot(
      state: MaintenanceState(),
      source: MaintenanceSource.defaultState,
      errorMessage: 'Maintenance non vérifiée : chargement en cours.',
    ),
  );

  Future<void>? _init;

  Stream<MaintenanceSnapshot> get stream => _controller.stream;

  MaintenanceSnapshot get current => state.value;

  bool get hasLocalOverride =>
      state.value.source == MaintenanceSource.localOverride;

  void _emit(MaintenanceSnapshot snapshot) {
    state.value = snapshot;
    if (!_controller.isClosed) _controller.add(snapshot);
  }

  /// Charge le cache puis tente une vérification distante. Idempotent.
  Future<void> initialize() => _init ??= _initialize();

  Future<void> _initialize() async {
    final cached = await _readCached();
    if (cached != null) _emit(cached);
    await refresh();
  }

  Map<String, dynamic> _serialize(MaintenanceSnapshot snapshot) =>
      <String, dynamic>{
        'state': snapshot.state.toJson(),
        'fetched_at': snapshot.fetchedAt?.toIso8601String(),
      };

  Future<MaintenanceSnapshot?> _readCached() async {
    final raw = await _cache.read();
    if (raw == null || raw.isEmpty) return null;
    try {
      final decoded = jsonDecode(raw);
      if (decoded is! Map<String, dynamic>) return null;
      // Nouveau format (wrapper) et ancien format (état brut) sont acceptés.
      final stateJson = decoded['state'] is Map<String, dynamic>
          ? decoded['state'] as Map<String, dynamic>
          : decoded;
      final fetched = decoded['fetched_at'];
      return MaintenanceSnapshot(
        state: MaintenanceState.fromJson(stateJson),
        source: MaintenanceSource.cache,
        fetchedAt: fetched is String ? DateTime.tryParse(fetched) : null,
        errorMessage: 'Hors ligne : dernier état connu, non vérifié.',
      );
    } on FormatException {
      return null;
    }
  }

  /// Comparaison explicite remote / dernier état connu : évite d'écrire le
  /// cache quand rien n'a changé, tout en actualisant la date de vérification.
  static bool _sameState(MaintenanceState a, MaintenanceState b) =>
      a.enabled == b.enabled &&
      MaintenanceState.safeMessage(a.message) ==
          MaintenanceState.safeMessage(b.message) &&
      a.startedAtSeconds == b.startedAtSeconds &&
      a.full == b.full &&
      a.ownerBypass == b.ownerBypass &&
      a.note == b.note;

  Future<Map<String, dynamic>> _fetchRemote() async {
    final response = await _client
        .get(Uri.parse(_remoteUrl))
        .timeout(AppConfig.networkTimeout);
    if (response.statusCode != 200) {
      throw StateError('Manifeste GitHub HTTP ${response.statusCode}');
    }
    final decoded = jsonDecode(response.body);
    if (decoded is! Map<String, dynamic>) {
      throw const FormatException('Manifeste maintenance illisible');
    }
    return decoded;
  }

  /// Vérifie le manifeste distant et met à jour l'état observable.
  Future<MaintenanceSnapshot> refresh() async {
    final cached = await _readCached();
    late final MaintenanceSnapshot base;
    try {
      final remote = MaintenanceState.fromJson(await _fetchRemote());
      final fresh = MaintenanceSnapshot(
        state: remote,
        source: MaintenanceSource.remote,
        fetchedAt: DateTime.now().toUtc(),
      );
      if (cached == null || !_sameState(cached.state, remote)) {
        await _cache.write(jsonEncode(_serialize(fresh)));
      }
      base = fresh;
    } on FormatException {
      base = _fallback(
        cached,
        'Manifeste maintenance illisible : état non vérifié.',
      );
    } on TimeoutException {
      base = _fallback(
        cached,
        'Réseau indisponible (délai dépassé) : dernier état connu, non vérifié.',
      );
    } catch (_) {
      base = _fallback(
        cached,
        'Réseau indisponible : dernier état connu, non vérifié.',
      );
    }

    final effective = await _applyLocalOverride(base);
    _emit(effective);
    return effective;
  }

  MaintenanceSnapshot _fallback(MaintenanceSnapshot? cached, String reason) {
    if (cached != null) return cached.copyWith(errorMessage: reason);
    return MaintenanceSnapshot(
      state: const MaintenanceState(),
      source: MaintenanceSource.defaultState,
      errorMessage: '$reason Aucun état connu : aucun verrouillage appliqué.',
    );
  }

  Future<MaintenanceSnapshot> _applyLocalOverride(
    MaintenanceSnapshot base,
  ) async {
    final raw = await _overrideCache.read();
    if (raw == null || raw.isEmpty) return base;
    try {
      final decoded = jsonDecode(raw);
      if (decoded is! Map<String, dynamic>) return base;
      final override = MaintenanceState.fromJson(decoded);
      final note = base.errorMessage == null
          ? null
          : '${base.errorMessage} (override local du propriétaire actif).';
      return base.copyWith(
        state: override,
        source: MaintenanceSource.localOverride,
        errorMessage: note,
      );
    } on FormatException {
      return base;
    }
  }

  /// Pose la surcharge locale du propriétaire sur cet appareil.
  Future<MaintenanceSnapshot> setOwnerState(MaintenanceState next) async {
    final safe = MaintenanceState(
      enabled: next.enabled,
      message: MaintenanceState.safeMessage(next.message),
      startedAt: next.enabled ? (next.startedAt ?? DateTime.now().toUtc()) : null,
      full: next.full,
      ownerBypass: next.ownerBypass,
      note: next.note,
    );
    await _overrideCache.write(jsonEncode(safe.toJson()));
    final result = MaintenanceSnapshot(
      state: safe,
      source: MaintenanceSource.localOverride,
      fetchedAt: DateTime.now().toUtc(),
    );
    _emit(result);
    return result;
  }

  /// Activation / désactivation depuis l'espace développeur.
  Future<MaintenanceSnapshot> setMaintenance({
    required bool enabled,
    String? message,
    bool? full,
    bool? ownerBypass,
  }) {
    final base = state.value.state;
    return setOwnerState(
      base.copyWith(
        enabled: enabled,
        message: message ?? base.message,
        startedAt: enabled ? DateTime.now().toUtc() : null,
        full: full ?? base.full,
        ownerBypass: ownerBypass ?? base.ownerBypass,
      ),
    );
  }

  /// Supprime la surcharge locale et revient au manifeste GitHub.
  Future<void> clearOwnerOverride() async {
    await _overrideCache.clear();
    await refresh();
  }

  /// Décision de verrouillage centralisée (à passer au widget parent).
  bool shouldLock({required bool isOwner}) =>
      state.value.state.shouldLock(isOwner: isOwner);

  /// JSON du manifeste à publier par le parent (copié depuis l'admin).
  String exportJson() => state.value.state.toJsonString();

  void dispose() {
    if (!_controller.isClosed) _controller.close();
    state.dispose();
    if (_ownsClient) _client.close();
  }
}
