import '../models/update_state.dart';
import '../models/version_info.dart';

/// Logique pure de comparaison de versions et d'évaluation d'état.
///
/// Aucune I/O : entièrement testable sans réseau ni plugin.
class VersionService {
  const VersionService();

  /// Découpe `2.3.7` en `[2, 3, 7]` (robuste aux préfixes/suffixes).
  static List<int> segments(String value) => value
      .split(RegExp(r'[^0-9]+'))
      .where((part) => part.isNotEmpty)
      .map((part) => int.tryParse(part) ?? 0)
      .toList(growable: false);

  /// -1 si `a < b`, 0 si égaux, 1 si `a > b`.
  int compareVersions(String a, String b) {
    final left = segments(a);
    final right = segments(b);
    final length = left.length > right.length ? left.length : right.length;
    for (var i = 0; i < length; i++) {
      final av = i < left.length ? left[i] : 0;
      final rv = i < right.length ? right[i] : 0;
      if (av > rv) return 1;
      if (av < rv) return -1;
    }
    return 0;
  }

  /// Une version est plus récente si sa version sémantique est supérieure,
  /// ou à version égale si son build est supérieur.
  bool isNewer(VersionInfo remote, String localVersion, int localBuild) {
    final byVersion = compareVersions(remote.version, localVersion);
    if (byVersion > 0) return true;
    if (byVersion < 0) return false;
    return remote.build > localBuild;
  }

  /// Vrai seulement si la release distante porte un VRAI asset APK exploitable.
  ///
  /// Critères : URL http(s) se terminant par `.apk`, taille annoncée > 0 et
  /// asset appartenant au tag annoncé (les URLs GitHub contiennent
  /// `/releases/download/<tag>/`). Sans cela, le lien de téléchargement serait
  /// inventé : on refuse de présenter une « nouvelle version » téléchargeable.
  bool hasRealApkAsset(VersionInfo remote) {
    final uri = Uri.tryParse(remote.apkUrl.trim());
    if (uri == null || !uri.isAbsolute) return false;
    if (uri.scheme != 'https' && uri.scheme != 'http') return false;
    if (uri.host.isEmpty) return false;
    if (!uri.path.toLowerCase().endsWith('.apk')) return false;
    if (remote.apkSize <= 0) return false;
    final tag = remote.tag.trim();
    if (tag.isNotEmpty && !uri.path.contains('/$tag/')) return false;
    return true;
  }

  /// Décide de l'état affiché. Une erreur réseau n'est PAS une mise à jour.
  UpdateSnapshot evaluate({
    required VersionInfo local,
    required VersionInfo? remote,
    String? errorMessage,
  }) {
    if (errorMessage != null && errorMessage.trim().isNotEmpty) {
      return UpdateSnapshot(
        availability: UpdateAvailability.offline,
        local: local,
        remote: local,
        message: errorMessage,
      );
    }
    if (remote == null) {
      return UpdateSnapshot(
        availability: UpdateAvailability.error,
        local: local,
        message: 'Aucune information de version disponible.',
      );
    }
    final available = isNewer(remote, local.version, local.build);
    return UpdateSnapshot(
      availability:
          available ? UpdateAvailability.available : UpdateAvailability.upToDate,
      local: local,
      remote: remote,
      message: available
          ? 'Nouvelle version disponible : ${remote.displayVersion}'
          : 'À jour — ${local.displayVersion}',
    );
  }
}
