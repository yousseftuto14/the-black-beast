import 'dart:io';

import 'package:http/http.dart' as http;
import 'package:url_launcher/url_launcher.dart';

import '../models/update_state.dart';
import '../models/version_info.dart';
import 'apk_verifier.dart';
import 'http.dart';
import 'native_install_service.dart';
import 'version_manifest_service.dart';
import 'version_service.dart';

/// Contrat consommé par l'interface, injectable dans les tests.
abstract class UpdateRepository {
  Future<UpdateSnapshot> check();

  /// Flux d'événements : progression réelle de 0 à 100 %, puis vérification.
  Stream<DownloadEvent> download(VersionInfo info);

  Future<void> install(String filePath);

  Future<void> openExternal(String url);

  void dispose();
}

class UpdateService implements UpdateRepository {
  UpdateService({
    VersionManifestService? manifest,
    VersionService? comparator,
    NativeInstallService? installer,
    http.Client? httpClient,
  })  : _manifest = manifest ?? VersionManifestService(client: httpClient),
        _versions = comparator ?? const VersionService(),
        _installer = installer ?? NativeInstallService(),
        _httpClient = httpClient ?? http.Client();

  final VersionManifestService _manifest;
  final VersionService _versions;
  final NativeInstallService _installer;
  final http.Client _httpClient;

  UpdateSnapshot? _last;
  UpdateSnapshot? get lastSnapshot => _last;

  /// Comparaison honnête : version PUIS build installés contre la dernière
  /// release GitHub, et seulement si celle-ci porte un vrai asset APK.
  @override
  Future<UpdateSnapshot> check() async {
    final local = _manifest.localManifest();
    try {
      final remote = await _manifest.fetchLatestRelease();
      final snapshot = _versions.evaluate(local: local, remote: remote);

      // Une release annoncée sans APK réel n'est pas une mise à jour
      // téléchargeable : on ne fabrique jamais un lien mort.
      if (snapshot.isAvailable && !_versions.hasRealApkAsset(remote)) {
        final honest = UpdateSnapshot(
          availability: UpdateAvailability.error,
          local: local,
          remote: local,
          message: 'La release ${remote.tag.isEmpty ? 'distante' : remote.tag} '
              'n’annonce aucun asset APK GitHub exploitable '
              '(taille inconnue ou asset absent) : téléchargement direct '
              'indisponible. Ouvrez l’onglet Téléchargements pour le site officiel.',
        );
        _last = honest;
        return honest;
      }

      _last = snapshot;
      return snapshot;
    } catch (error) {
      final snapshot = _versions.evaluate(
        local: local,
        remote: local,
        errorMessage:
            'Hors ligne — version locale ${local.displayVersion} affichée. '
            'GitHub Releases est injoignable (${_short(error)}).',
      );
      _last = snapshot;
      return snapshot;
    }
  }

  @override
  Stream<DownloadEvent> download(VersionInfo info) async* {
    yield const DownloadEvent(
      DownloadPhase.downloading,
      0,
      message: 'Connexion à GitHub Releases…',
    );

    // Sans taille connue, aucune progression réelle n'est calculable : on
    // refuse le flux au lieu d'afficher un pourcentage inventé.
    if (info.apkSize <= 0) {
      yield const DownloadEvent(
        DownloadPhase.failed,
        0,
        message: 'Taille de l’APK inconnue : téléchargement direct indisponible. '
            'Utilisez l’option 2 (site officiel github.io).',
      );
      return;
    }

    File? target;
    IOSink? sink;
    try {
      final response =
          await httpGetStream(Uri.parse(info.apkUrl), client: _httpClient);
      if (response.statusCode != 200) {
        throw StateError('Téléchargement interrompu : HTTP ${response.statusCode}');
      }

      final advertised = response.contentLength;
      final double progressTotal =
          (advertised != null && advertised > 0) ? advertised.toDouble() : info.apkSize.toDouble();
      final expectedSize = info.apkSize;
      final directory = await _resolveDirectory();
      target = File('${directory.path}${Platform.pathSeparator}${info.fileName}');
      sink = target.openWrite();
      final hasher = ApkHasher();
      var received = 0;

      await for (final chunk in response.stream) {
        sink.add(chunk);
        hasher.add(chunk);
        received += chunk.length;
        final progress =
            (received / progressTotal).clamp(0.0, 1.0).toDouble();
        yield DownloadEvent(DownloadPhase.downloading, progress);
      }
      await sink.close();
      sink = null;

      yield const DownloadEvent(
        DownloadPhase.verifying,
        1,
        message: 'Vérification de l’intégrité (taille + SHA-256)…',
      );
      hasher.verify(
        expectedSize: expectedSize,
        expectedSha256: info.hasVerifiableDigest ? info.apkSha256 : null,
      );

      yield DownloadEvent(
        DownloadPhase.ready,
        1,
        message: target.path,
      );
    } catch (error) {
      // Fichier partiel supprimé : on ne propose jamais un APK incomplet.
      if (sink != null) {
        try {
          await sink.close();
        } catch (_) {
          // Le message principal reste le plus utile.
        }
      }
      if (target != null && await target.exists()) {
        try {
          await target.delete();
        } catch (_) {
          // Le message principal reste le plus utile.
        }
      }
      yield DownloadEvent(
        DownloadPhase.failed,
        0,
        message: 'Téléchargement échoué : ${_short(error)}',
      );
    }
  }

  @override
  Future<void> install(String filePath) async {
    if (!await _installer.ensurePermission()) {
      throw const NativeInstallException(
        'PERMISSION_REFUSED',
        'Autorisation « installer des applications inconnues » refusée : '
        'ouvrez les réglages Android puis réessayez, '
        'ou utilisez l’option 2 (site officiel github.io).',
      );
    }
    await _installer.installApk(filePath);
  }

  @override
  Future<void> openExternal(String url) async {
    final uri = Uri.parse(url);
    final launched = await launchUrl(uri, mode: LaunchMode.externalApplication);
    if (!launched) {
      throw StateError('Impossible d’ouvrir $url');
    }
  }

  @override
  void dispose() => _httpClient.close();

  Future<Directory> _resolveDirectory() async {
    String? nativePath;
    try {
      nativePath = await _installer.getDownloadPath();
    } catch (_) {
      // Pas encore de pont natif : repli sur le dossier temporaire système.
    }
    final Directory directory =
        (nativePath != null && nativePath.isNotEmpty)
            ? Directory(nativePath)
            : Directory.systemTemp;
    if (!await directory.exists()) {
      await directory.create(recursive: true);
    }
    return directory;
  }

  String _short(Object error) {
    final text = error.toString();
    if (text.length <= 160) return text;
    return '${text.substring(0, 157)}…';
  }
}
