import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:the_golden_beast/config/app_config.dart';
import 'package:the_golden_beast/models/update_state.dart';
import 'package:the_golden_beast/models/version_info.dart';
import 'package:the_golden_beast/services/apk_verifier.dart';
import 'package:the_golden_beast/services/version_service.dart';

void main() {
  const service = VersionService();
  final local = VersionInfo.fromManifest();

  group('évaluation de l’état', () {
    test('à jour quand la distante est identique', () {
      final snapshot = service.evaluate(local: local, remote: local);
      expect(snapshot.availability, UpdateAvailability.upToDate);
      expect(snapshot.isAvailable, isFalse);
      expect(snapshot.message, contains('À jour'));
    });

    test('nouvelle version disponible quand la distante est supérieure', () {
      const remote = VersionInfo(
        version: '2.4.0',
        build: 119,
        tag: 'v2.4.0-b119',
        noticeId: '',
        apkUrl: 'https://example.invalid/a.apk',
        apkSha256: '',
        apkSize: 0,
        githubUrl: 'https://example.invalid',
        downloadsUrl: 'https://example.invalid',
        releaseNotes: '',
      );
      final snapshot = service.evaluate(local: local, remote: remote);
      expect(snapshot.availability, UpdateAvailability.available);
      expect(snapshot.message, contains('2.4.0'));
    });

    test('hors ligne : repli sur la version locale, pas de fausse mise à jour', () {
      final snapshot = service.evaluate(
        local: local,
        remote: local,
        errorMessage: 'réseau indisponible',
      );
      expect(snapshot.availability, UpdateAvailability.offline);
      expect(snapshot.isAvailable, isFalse);
      expect(snapshot.message, contains('réseau indisponible'));
    });

    test('erreur explicite quand aucune version n’est disponible', () {
      expect(
        service.evaluate(local: local, remote: null).availability,
        UpdateAvailability.error,
      );
    });
  });

  group('parsing de la release GitHub', () {
    test('le tag central reprend le SHA-256 de la source de vérité', () {
      final release = VersionInfo.fromReleaseJson(<String, dynamic>{
        'tag_name': AppConfig.releaseTag,
        'html_url': AppConfig.releasesLatestUrl,
        'body': 'notes',
        'assets': <dynamic>[
          <String, dynamic>{
            'name': AppConfig.apkFileName,
            'browser_download_url': AppConfig.apkUrl,
            'size': AppConfig.apkSize,
            'digest': 'sha256:0000000000000000000000000000000000000000000000000000000000000000',
          },
        ],
      });
      expect(release.version, AppConfig.appVersion);
      expect(release.build, AppConfig.appBuild);
      expect(release.apkSha256, AppConfig.apkSha256);
      expect(
        release.hasVerifiableDigest,
        AppConfig.apkSha256.length == 64 ? isTrue : isFalse,
      );
    });

    test('un asset sans digest n’est pas présenté comme vérifié', () {
      final release = VersionInfo.fromReleaseJson(<String, dynamic>{
        'tag_name': 'v9.9.9-b999',
        'assets': <dynamic>[
          <String, dynamic>{
            'name': 'other.apk',
            'browser_download_url': 'https://example.invalid/other.apk',
          },
        ],
      });
      expect(release.hasVerifiableDigest, isFalse);
      expect(release.apkSha256, isEmpty);
    });
  });

  group('vérification APK', () {
    final bytes = utf8.encode('contenu-apk-de-test');
    final digest = ApkVerifier.sha256Hex(bytes);

    test('accepte une empreinte et une taille conformes', () {
      expect(
        () => ApkVerifier.verify(
          bytes,
          expectedSize: bytes.length,
          expectedSha256: digest,
        ),
        returnsNormally,
      );
    });

    test('rejette une taille différente', () {
      expect(
        () => ApkVerifier.verify(
          bytes,
          expectedSize: bytes.length + 1,
          expectedSha256: digest,
        ),
        throwsA(isA<ApkVerificationException>()),
      );
    });

    test('rejette une empreinte différente', () {
      expect(
        () => ApkVerifier.verify(
          bytes,
          expectedSha256: '0' * 64,
        ),
        throwsA(isA<ApkVerificationException>()),
      );
    });

    test('rejette l’absence d’empreinte au lieu de passer silencieusement', () {
      expect(
        () => ApkVerifier.verify(bytes),
        throwsA(isA<ApkVerificationException>()),
      );
    });
  });
}
