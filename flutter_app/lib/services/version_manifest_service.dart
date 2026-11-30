import 'dart:convert';

import 'package:http/http.dart' as http;

import '../config/app_config.dart';
import '../models/version_info.dart';

/// Charge la version : miroir local (offline-first) puis release GitHub.
///
/// Aucun Render, aucun backend applicatif : GitHub Releases est la seule
/// source distante.
class VersionManifestService {
  VersionManifestService({http.Client? client})
      : _client = client ?? http.Client();

  final http.Client _client;

  /// Valeurs `VERSIONS_CENTRALES.json` injectées à la compilation.
  VersionInfo localManifest() => VersionInfo.fromManifest();

  Future<VersionInfo> fetchLatestRelease() async {
    final response = await _client
        .get(Uri.parse(AppConfig.releasesApiUrl))
        .timeout(AppConfig.networkTimeout);
    if (response.statusCode != 200) {
      throw StateError('GitHub Releases a répondu HTTP ${response.statusCode}');
    }
    final decoded = jsonDecode(response.body);
    if (decoded is! Map<String, dynamic>) {
      throw const FormatException('Release GitHub illisible');
    }
    return VersionInfo.fromReleaseJson(decoded);
  }

  void dispose() => _client.close();
}
