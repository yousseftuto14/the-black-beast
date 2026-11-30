/// Historique réduit des releases installables, extrait de
/// `00_PILOTAGE/VERSIONS_CENTRALES.json` (entrée `beast`).
///
/// Ces constantes alimentent l'écran « Téléchargements » hors ligne.
/// Aucune écriture réseau, aucun backend : GitHub Releases reste la source
/// distante pour la vérification, ces valeurs sont un miroir local honnête.
class InstallableRelease {
  const InstallableRelease({
    required this.version,
    required this.build,
    required this.tag,
    required this.fileName,
    required this.url,
    this.sha256 = '',
    this.size = 0,
  });

  final String version;
  final int build;
  final String tag;
  final String fileName;
  final String url;
  final String sha256;
  final int size;

  String get label => 'v$version · build $build';
}

class ReleaseHistory {
  const ReleaseHistory._();

  static const List<InstallableRelease> installables =
      <InstallableRelease>[
    InstallableRelease(
      version: '2.3.7',
      build: 118,
      tag: 'v2.3.7-b118',
      fileName: 'TheGoldenBeast-v2.3.7-b118.apk',
      url:
          'https://github.com/yousseftuto14/the-black-beast/releases/download/v2.3.7-b118/TheGoldenBeast-v2.3.7-b118.apk',
      sha256:
          '23315b047081185cff0321887bfa11fd256360c9363baea79dbcef7b12b19675',
      size: 38794143,
    ),
    InstallableRelease(
      version: '2.3.6',
      build: 117,
      tag: 'v2.3.6-b117',
      fileName: 'TheGoldenBeast-v2.3.6-b117.apk',
      url:
          'https://github.com/yousseftuto14/the-black-beast/releases/download/v2.3.6-b117/TheGoldenBeast-v2.3.6-b117.apk',
      sha256:
          'f797d8ca1e2583b5bc86d53a9cf45e06fe21f4672c29dc6329be818055d56f08',
      size: 38793924,
    ),
    InstallableRelease(
      version: '2.2.23',
      build: 108,
      tag: 'v2.2.23-b108',
      fileName: 'TheGoldenBeast-v2.2.23-b108.apk',
      url:
          'https://github.com/yousseftuto14/the-black-beast/releases/download/v2.2.23-b108/TheGoldenBeast-v2.2.23-b108.apk',
      sha256:
          'b0b9598c591c2296602de9b451b28921c830a8d217e96c451734cc77afd6a3b5',
      size: 38790398,
    ),
  ];

  /// Tags sources uniquement : aucun APK publié, information honnête.
  static const List<String> sourceOnlyTags = <String>[
    'v2.2.24-b109',
    'v2.2.25-b110',
    'v2.3.0-b111',
    'v2.3.1-b112',
  ];
}
