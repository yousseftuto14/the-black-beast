import 'dart:convert';

import 'package:crypto/crypto.dart';

/// Vérification intégrité de l'APK téléchargé (taille + SHA-256).
///
/// Fonction pure, testable sans réseau : l'échec est explicite et n'est jamais
/// transformé en succès silencieux.
class ApkVerificationException implements Exception {
  const ApkVerificationException(this.message);

  final String message;

  @override
  String toString() => 'ApkVerificationException: $message';
}

class ApkVerifier {
  const ApkVerifier();

  static String sha256Hex(List<int> bytes) => sha256.convert(bytes).toString();

  /// Vérifie un APK déjà entièrement chargé en mémoire (API publique stable).
  static void verify(
    List<int> bytes, {
    int? expectedSize,
    String? expectedSha256,
  }) {
    _verify(
      received: bytes.length,
      digest: sha256Hex(bytes),
      expectedSize: expectedSize,
      expectedSha256: expectedSha256,
    );
  }

  /// Contrôle partagé par [verify] et [ApkHasher].
  static void _verify({
    required int received,
    required String digest,
    int? expectedSize,
    String? expectedSha256,
  }) {
    if (expectedSize != null && expectedSize > 0 && received != expectedSize) {
      throw ApkVerificationException(
        'Taille inattendue : $received octets reçus, '
        '$expectedSize attendus.',
      );
    }
    final sha = expectedSha256?.trim().toLowerCase() ?? '';
    if (sha.isEmpty) {
      throw const ApkVerificationException(
        'Aucun SHA-256 fourni pour cette release : vérification impossible. '
        'Utilisez le lien officiel (option 2).',
      );
    }
    if (sha.length != 64 || RegExp(r'[^0-9a-f]').hasMatch(sha)) {
      throw const ApkVerificationException('SHA-256 fourni invalide.');
    }
    final actual = digest.toLowerCase();
    if (actual != sha) {
      throw ApkVerificationException(
        'Empreinte SHA-256 non conforme : attendu $sha, obtenu $actual.',
      );
    }
  }
}

/// Empreinte SHA-256 calculée au fil des chunks HTTP.
///
/// Évite de garder l'APK entier en mémoire : la taille et l'empreinte sont
/// vérifiées sur les octets réellement reçus, avec le même contrôle que
/// [ApkVerifier.verify].
class ApkHasher {
  ApkHasher() : _result = _DigestSink() {
    _sink = sha256.startChunkedConversion(_result);
  }

  final _DigestSink _result;
  late final ByteConversionSink _sink;

  /// Nombre d'octets réellement reçus.
  int received = 0;

  void add(List<int> chunk) {
    _sink.add(chunk);
    received += chunk.length;
  }

  String get digest => _result.value?.toString() ?? '';

  /// Finalise l'empreinte puis vérifie taille + SHA-256.
  void verify({int? expectedSize, String? expectedSha256}) {
    _sink.close();
    ApkVerifier._verify(
      received: received,
      digest: digest,
      expectedSize: expectedSize,
      expectedSha256: expectedSha256,
    );
  }
}

class _DigestSink implements Sink<Digest> {
  Digest? value;

  @override
  void add(Digest data) => value = data;

  @override
  void close() {}
}
