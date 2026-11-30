import '../config/app_config.dart';

/// Représente une version : manifeste local (hors ligne) ou release GitHub.
class VersionInfo {
  final String version;
  final int build;
  final String tag;
  final String noticeId;
  final String apkUrl;
  final String apkSha256;
  final int apkSize;
  final String githubUrl;
  final String downloadsUrl;
  final String releaseNotes;

  const VersionInfo({
    required this.version,
    required this.build,
    required this.tag,
    required this.noticeId,
    required this.apkUrl,
    required this.apkSha256,
    required this.apkSize,
    required this.githubUrl,
    required this.downloadsUrl,
    required this.releaseNotes,
  });

  /// Miroir local de VERSIONS_CENTRALES.json : fonctionne sans réseau.
  factory VersionInfo.fromManifest() => const VersionInfo(
        version: AppConfig.appVersion,
        build: AppConfig.appBuild,
        tag: AppConfig.releaseTag,
        noticeId: AppConfig.noticeId,
        apkUrl: AppConfig.apkUrl,
        apkSha256: AppConfig.apkSha256,
        apkSize: AppConfig.apkSize,
        githubUrl: AppConfig.releasesLatestUrl,
        downloadsUrl: AppConfig.downloadsSiteUrl,
        releaseNotes: 'Version centrale 2.3.7 : application native Flutter, '
            'vérification SHA-256 et installation directe depuis GitHub Releases.',
      );

  /// Ancien contrat `/api/version` (conservé pour compatibilité, sans backend).
  factory VersionInfo.fromJson(Map<String, dynamic> json) {
    final tag = (json['tag'] ?? json['tag_name'] ?? AppConfig.releaseTag).toString();
    final parsed = VersionTag.parse(tag);
    return VersionInfo(
      version: (json['version'] ?? parsed.version).toString(),
      build: int.tryParse('${json['build']}') ?? parsed.build,
      tag: tag,
      noticeId: (json['noticeId'] ?? '').toString(),
      apkUrl: (json['apkUrl'] ?? AppConfig.apkUrl).toString(),
      apkSha256: (json['apkSha256'] ?? json['sha256'] ?? '').toString(),
      apkSize: int.tryParse('${json['apkTaille'] ?? json['size']}') ?? 0,
      githubUrl: (json['githubUrl'] ?? AppConfig.releasesLatestUrl).toString(),
      downloadsUrl:
          (json['siteTelechargements'] ?? AppConfig.downloadsSiteUrl).toString(),
      releaseNotes: (json['releaseNotes'] ?? '').toString(),
    );
  }

  /// Réponse `GET /repos/.../releases/latest` de GitHub.
  ///
  /// Quand le tag correspond au manifeste central, le SHA-256 et la taille
  /// centrally vérifiés sont repris (source de vérité unique). Sinon, on
  /// utilise ceux de l'asset GitHub, et on signale l'absence de digest par
  /// une chaîne vide plutôt que d'inventer une vérification.
  factory VersionInfo.fromReleaseJson(Map<String, dynamic> json) {
    final tag = (json['tag_name'] ?? '').toString();
    final parsed = VersionTag.parse(tag);
    final assets = json['assets'];
    Map<String, dynamic>? apkAsset;
    if (assets is List) {
      for (final candidate in assets) {
        if (candidate is Map<String, dynamic>) {
          final name = (candidate['name'] ?? '').toString().toLowerCase();
          if (name.endsWith('.apk')) {
            apkAsset = candidate;
            break;
          }
        }
      }
    }

    final bool isCentral = tag == AppConfig.releaseTag;
    final String assetUrl =
        (apkAsset?['browser_download_url'] ?? AppConfig.apkUrl).toString();
    final int assetSize =
        int.tryParse('${apkAsset?['size'] ?? ''}') ?? (isCentral ? AppConfig.apkSize : 0);
    final String rawDigest = (apkAsset?['digest'] ?? '').toString();
    final String assetSha = rawDigest.startsWith('sha256:')
        ? rawDigest.substring(7)
        : rawDigest;
    final String sha = isCentral ? AppConfig.apkSha256 : assetSha;

    final int size = isCentral && assetSize > 0 && assetSize != AppConfig.apkSize
        ? assetSize
        : (isCentral ? AppConfig.apkSize : assetSize);

    return VersionInfo(
      version: parsed.version.isEmpty ? AppConfig.appVersion : parsed.version,
      build: parsed.build,
      tag: tag,
      noticeId: isCentral ? AppConfig.noticeId : '',
      apkUrl: assetUrl,
      apkSha256: sha,
      apkSize: size,
      githubUrl: (json['html_url'] ?? AppConfig.releasesLatestUrl).toString(),
      downloadsUrl: AppConfig.downloadsSiteUrl,
      releaseNotes: ((json['body'] ?? '').toString()).trim(),
    );
  }

  String get displayVersion => 'v$version (build $build)';

  /// Nom de fichier dérivé de l'URL, sans jamais renommer l'asset distant.
  String get fileName {
    final segment = Uri.tryParse(apkUrl)?.pathSegments.lastWhere(
          (s) => s.isNotEmpty,
          orElse: () => AppConfig.apkFileName,
        );
    return (segment == null || segment.isEmpty) ? AppConfig.apkFileName : segment;
  }

  /// Vrai seulement si un SHA-256 exploitable est disponible.
  bool get hasVerifiableDigest => apkSha256.length == 64;
}

/// Parse un tag `vX.Y.Z-bN` (ou `X.Y.Z`) sans jamais lever d'exception.
class VersionTag {
  const VersionTag(this.version, this.build);

  final String version;
  final int build;

  static VersionTag parse(String tag) {
    final cleaned = tag.trim().replaceFirst(RegExp(r'^v'), '');
    final parts = cleaned.split(RegExp(r'[-+]'));
    final String version = parts.isEmpty ? '0.0.0' : parts.first;
    int build = 0;
    for (final part in parts.skip(1)) {
      final match = RegExp(r'^b(\d+)$', caseSensitive: false).firstMatch(part);
      if (match != null) {
        build = int.tryParse(match.group(1)!) ?? 0;
        break;
      }
    }
    return VersionTag(version, build);
  }
}
