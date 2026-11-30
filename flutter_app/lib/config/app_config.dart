/// Configuration compile-time de The Golden Beast.
///
/// Les valeurs par défaut reproduisent fidèlement la source de vérité
/// `00_PILOTAGE/VERSIONS_CENTRALES.json` (entrée `beast`, version 2.3.9 / build 120).
/// Elles peuvent être surchargées à la compilation, sans backend ni Render :
///
/// ```text
/// flutter build apk --release \
///   --dart-define=GB_APP_VERSION=2.3.7 \
///   --dart-define=GB_APP_BUILD=118 \
///   --dart-define=GB_NOTICE_ID=2026-11-29-v2.3.7-b118 \
///   --dart-define=GB_RELEASE_TAG=v2.3.7-b118 \
///   --dart-define=GB_APK_FILE=TheGoldenBeast-v2.3.7-b118.apk \
///   --dart-define=GB_APK_URL=https://github.com/.../TheGoldenBeast-v2.3.7-b118.apk \
///   --dart-define=GB_APK_SHA256=23315b... \
///   --dart-define=GB_APK_SIZE=38794143
/// ```
///
/// Aucune valeur n'est inventée : en l'absence de `--dart-define`, ce sont les
/// valeurs centrales qui sont utilisées. La vérification `noticeId` permet de
/// détecter une divergence entre l'APK installé et la release publiée.
class AppConfig {
  const AppConfig._();

  static const String appName = 'The Golden Beast';

  /// Version/build de l'APKFlutter en cours d'exécution (pour comparaison).
  static const String appVersion =
      String.fromEnvironment('GB_APP_VERSION', defaultValue: '2.3.9');
  static const int appBuild =
      int.fromEnvironment('GB_APP_BUILD', defaultValue: 120);
  static const String noticeId = String.fromEnvironment(
    'GB_NOTICE_ID',
    defaultValue: '2026-11-30-v2.3.9-b120',
  );

  /// Valeurs de la release centrale (manifest local hors ligne).
  static const String releaseTag =
      String.fromEnvironment('GB_RELEASE_TAG', defaultValue: 'v2.3.9-b120');
  static const String apkFileName = String.fromEnvironment(
    'GB_APK_FILE',
    defaultValue: 'TheGoldenBeast-v2.3.9-b120.apk',
  );
  static const String apkUrl = String.fromEnvironment(
    'GB_APK_URL',
    defaultValue:
        'https://github.com/yousseftuto14/the-black-beast/releases/download/v2.3.9-b120/TheGoldenBeast-v2.3.9-b120.apk',
  );
  static const String apkSha256 = String.fromEnvironment(
    'GB_APK_SHA256',
    defaultValue: '',
  );
  static const int apkSize =
      int.fromEnvironment('GB_APK_SIZE', defaultValue: 0);

  /// Points d'accès publics (tous en lecture seule).
  static const String repositoryUrl =
      'https://github.com/yousseftuto14/the-black-beast';
  static const String releasesLatestUrl = '$repositoryUrl/releases/latest';
  static const String releasesApiUrl =
      'https://api.github.com/repos/yousseftuto14/the-black-beast/releases/latest';
  static const String downloadsSiteUrl =
      'https://yousseftuto14.github.io/golden-beast-downloads.html';
  static const String dedicatedSiteUrl =
      'https://yousseftuto14.github.io/the-golden-beast-site-v2/';
  static const String projectSiteUrl =
      'https://yousseftuto14.github.io/the-golden-beast.html';
  static const String liveAppUrl =
      'https://yousseftuto14.github.io/beast/index.html';

  static const Duration networkTimeout = Duration(seconds: 15);
}
