import 'dart:async';
import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:the_golden_beast/models/maintenance_state.dart';
import 'package:the_golden_beast/services/dev_gate_service.dart';
import 'package:the_golden_beast/services/maintenance_service.dart';

/// Client HTTP factice : aucun réseau, réponse contrôlée par le test.
class FakeMaintenanceClient extends MockClient {
  FakeMaintenanceClient({
    this.body = '{}',
    this.statusCode = 200,
    this.timeout = false,
  }) : super((request) async {
          _calls++;
          if (_lastClient?.timeout ?? false) {
            throw TimeoutException('réseau indisponible', const Duration(seconds: 1));
          }
          return http.Response(
            _lastClient?.body ?? '{}',
            _lastClient?.statusCode ?? 200,
          );
        }) {
    _lastClient = this;
  }

  static int _calls = 0;
  static FakeMaintenanceClient? _lastClient;

  final int startCalls = _calls;

  final String body;
  final int statusCode;
  final bool timeout;

  int get calls => _calls - startCalls;
}

const String _remoteDisabled = '{"enabled":false,"message":"The Golden Beast '
    'est en maintenance","started_at":0,"full":false,"owner_bypass":true,'
    '"note":"controle via espace developpeur"}';

MaintenanceService _service(
  FakeMaintenanceClient client, {
  String? cached,
  String? override,
}) {
  final cache = InMemoryMaintenanceCache();
  final overrideCache = InMemoryMaintenanceCache();
  if (cached != null) unawaited(cache.write(cached));
  if (override != null) unawaited(overrideCache.write(override));
  return MaintenanceService(
    client: client,
    cache: cache,
    overrideCache: overrideCache,
    remoteUrl: 'https://example.invalid/maintenance.json',
  );
}

void main() {
  group('transitions d’état de la maintenance', () {
    test('activation puis désactivation réversible, avec message conservé', () async {
      final client = FakeMaintenanceClient(body: _remoteDisabled);
      final service = _service(client);
      addTearDown(() => service.dispose());

      final on = await service.setMaintenance(
        enabled: true,
        message: 'Intervention en cours',
        full: true,
      );
      expect(on.state.enabled, isTrue);
      expect(on.state.full, isTrue);
      expect(on.state.message, 'Intervention en cours');
      expect(on.source, MaintenanceSource.localOverride);
      expect(service.current.state.enabled, isTrue);
      expect(service.hasLocalOverride, isTrue);
      expect(service.shouldLock(isOwner: false), isTrue);
      expect(service.shouldLock(isOwner: true), isFalse);

      final off = await service.setMaintenance(enabled: false);
      expect(off.state.enabled, isFalse);
      expect(off.state.startedAt, isNull);
      expect(off.state.message, 'Intervention en cours');
      expect(service.shouldLock(isOwner: false), isFalse);
      expect(service.shouldLock(isOwner: true), isFalse);
    });

    test('les transitions sont observables sur le flux', () async {
      final service = _service(FakeMaintenanceClient(body: _remoteDisabled));
      addTearDown(() => service.dispose());
      final snapshots = <MaintenanceSnapshot>[];
      final subscription = service.stream.listen(snapshots.add);

      await service.setMaintenance(enabled: true, message: 'Patch');
      await service.setMaintenance(enabled: false);
      await Future<void>.delayed(Duration.zero);
      await subscription.cancel();

      expect(snapshots.length, 2);
      expect(snapshots.first.state.enabled, isTrue);
      expect(snapshots.last.state.enabled, isFalse);
    });

    test('le libellé est normalisé : jamais le nom du profil', () {
      final fromRemote = MaintenanceState.fromJson(<String, dynamic>{
        'enabled': true,
        'message': 'Youssef fait une maintenance',
      });
      expect(fromRemote.message.toLowerCase(), contains('the golden beast'));
      expect(fromRemote.message.toLowerCase(), isNot(contains('youssef')));
      expect(
        MaintenanceState.safeMessage('   '),
        kDefaultMaintenanceMessage,
      );
      expect(
        MaintenanceState.defaultMessage.toLowerCase(),
        contains('golden beast'),
      );
    });

    test('repli hors ligne : dernier état connu, explicitement non vérifié', () async {
      final cached = jsonEncode(<String, dynamic>{
        'state': const MaintenanceState(enabled: true, message: 'Patch en cours').toJson(),
        'fetched_at': DateTime.now().toUtc().toIso8601String(),
      });
      final service = _service(
        FakeMaintenanceClient(timeout: true),
        cached: cached,
      );
      addTearDown(() => service.dispose());

      final snapshot = await service.refresh();
      expect(snapshot.source, MaintenanceSource.cache);
      expect(snapshot.state.enabled, isTrue);
      expect(snapshot.isOfflineFallback, isTrue);
      expect(snapshot.errorMessage, isNotNull);
      expect(snapshot.errorMessage!, contains('non vérifié'));
      expect(snapshot.isFresh, isFalse);
    });

    test('sans cache ni réseau : état sain par défaut, aucun verrouillage', () async {
      final service = _service(FakeMaintenanceClient(timeout: true));
      addTearDown(() => service.dispose());

      final snapshot = await service.refresh();
      expect(snapshot.source, MaintenanceSource.defaultState);
      expect(snapshot.state.enabled, isFalse);
      expect(service.shouldLock(isOwner: false), isFalse);
      expect(snapshot.errorMessage, contains('Aucun état connu'));
    });

    test('manifeste GitHub vérifié puis retrait de la surcharge propriétaire', () async {
      final client = FakeMaintenanceClient(body: _remoteDisabled);
      final service = _service(client);
      addTearDown(() => service.dispose());

      final remote = await service.refresh();
      expect(remote.source, MaintenanceSource.remote);
      expect(remote.isFresh, isTrue);
      expect(remote.state.enabled, isFalse);
      expect(client.calls, 1);

      await service.setMaintenance(enabled: true, message: 'Override local');
      expect(service.hasLocalOverride, isTrue);

      await service.clearOwnerOverride();
      expect(service.hasLocalOverride, isFalse);
      expect(service.current.source, MaintenanceSource.remote);
      expect(service.current.state.enabled, isFalse);
      expect(client.calls, 2);
      expect(service.exportJson(), isNot(contains('youssef')));
    });
  });

  group('séparation développeur / membre (règle 260)', () {
    test('la route admin n’existe que dans un build développeur', () {
      const memberGate = DevGateService(override: false);
      const developerGate = DevGateService(override: true);

      expect(memberGate.isDeveloper, isFalse);
      expect(developerGate.isDeveloper, isTrue);
      expect(memberGate.allowsDeveloperRoute(DevGateService.adminRouteName), isFalse);
      expect(developerGate.allowsDeveloperRoute(DevGateService.adminRouteName), isTrue);
      expect(developerGate.allowsDeveloperRoute('/home'), isFalse);
    });
  });
}
