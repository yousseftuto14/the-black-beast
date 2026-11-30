import 'package:flutter_test/flutter_test.dart';
import 'package:the_golden_beast/models/version_info.dart';
import 'package:the_golden_beast/services/version_service.dart';

VersionInfo _info(String version, int build) => VersionInfo(
      version: version,
      build: build,
      tag: 'v$version-b$build',
      noticeId: '',
      apkUrl: 'https://example.invalid/app.apk',
      apkSha256: '',
      apkSize: 0,
      githubUrl: 'https://example.invalid',
      downloadsUrl: 'https://example.invalid',
      releaseNotes: '',
    );

void main() {
  const service = VersionService();

  group('compareVersions', () {
    test('compare les segments numériquement, pas lexicographiquement', () {
      expect(service.compareVersions('2.10.0', '2.9.9'), 1);
      expect(service.compareVersions('2.3.7', '2.3.6'), 1);
      expect(service.compareVersions('2.3.7', '2.3.7'), 0);
      expect(service.compareVersions('2.2.23', '2.3.0'), -1);
    });

    test('tolère les préfixes et suffixes', () {
      expect(VersionService.segments('v2.3.7-b118'), <int>[2, 3, 7, 118]);
      expect(
        service.compareVersions(VersionTag.parse('v2.3.7-b118').version, '2.3.7'),
        0,
      );
    });
  });

  group('isNewer', () {
    test('version supérieure = nouvelle version', () {
      expect(service.isNewer(_info('2.3.8', 0), '2.3.7', 118), isTrue);
    });

    test('version inférieure = jamais une nouvelle version', () {
      expect(service.isNewer(_info('2.2.23', 999), '2.3.7', 118), isFalse);
    });

    test('à version égale, seul un build supérieur compte', () {
      expect(service.isNewer(_info('2.3.7', 119), '2.3.7', 118), isTrue);
      expect(service.isNewer(_info('2.3.7', 118), '2.3.7', 118), isFalse);
      expect(service.isNewer(_info('2.3.7', 117), '2.3.7', 118), isFalse);
    });
  });

  group('VersionTag.parse', () {
    test('extrait version et build du tag central', () {
      final tag = VersionTag.parse('v2.3.7-b118');
      expect(tag.version, '2.3.7');
      expect(tag.build, 118);
    });

    test('ne lève pas sur un tag inhabituel', () {
      final tag = VersionTag.parse('release');
      expect(tag.version, 'release');
      expect(tag.build, 0);
    });
  });
}
