import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:the_golden_beast/app.dart';
import 'package:the_golden_beast/models/update_state.dart';
import 'package:the_golden_beast/models/version_info.dart';
import 'package:the_golden_beast/services/update_service.dart';
import 'package:the_golden_beast/widgets/golden_logo.dart';

/// Dépôt factice : aucun réseau, aucun canal natif pendant les tests.
class FakeUpdateRepository implements UpdateRepository {
  FakeUpdateRepository({UpdateSnapshot? snapshot})
      : _snapshot = snapshot ??
            UpdateSnapshot(
              availability: UpdateAvailability.upToDate,
              local: VersionInfo.fromManifest(),
              remote: VersionInfo.fromManifest(),
              message: 'À jour',
            );

  final UpdateSnapshot _snapshot;

  @override
  Future<UpdateSnapshot> check() async => _snapshot;

  @override
  Stream<DownloadEvent> download(VersionInfo info) async* {
    yield const DownloadEvent(DownloadPhase.downloading, 0);
    yield const DownloadEvent(DownloadPhase.downloading, 0.5);
    yield const DownloadEvent(DownloadPhase.downloading, 1);
    yield const DownloadEvent(DownloadPhase.ready, 1,
        message: '/tmp/TheGoldenBeast.apk');
  }

  @override
  Future<void> install(String filePath) async {}

  @override
  Future<void> openExternal(String url) async {}

  @override
  void dispose() {}
}

void main() {
  testWidgets('à jour : aucun bandeau ni bouton de mise à jour', (tester) async {
    await tester.pumpWidget(GoldenBeastApp(
      updateRepository: FakeUpdateRepository(),
    ));
    await tester.pump(const Duration(milliseconds: 50));

    expect(find.byType(MaterialApp), findsOneWidget);
    expect(find.byType(GoldenBeastLogo), findsWidgets);
    expect(find.textContaining('À jour'), findsWidgets);
    expect(find.text('1 · Installer ici'), findsNothing);
    expect(find.text('2 · Site github.io'), findsNothing);
  });

  testWidgets('nouvelle version : deux choix côte à côte', (tester) async {
    final local = VersionInfo.fromManifest();
    const remote = VersionInfo(
      version: '2.4.0',
      build: 119,
      tag: 'v2.4.0-b119',
      noticeId: '',
      apkUrl: 'https://example.invalid/app.apk',
      apkSha256: '',
      apkSize: 0,
      githubUrl: 'https://example.invalid/release',
      downloadsUrl: 'https://example.invalid/downloads',
      releaseNotes: 'Notes de release',
    );
    final repository = FakeUpdateRepository(
      snapshot: UpdateSnapshot(
        availability: UpdateAvailability.available,
        local: local,
        remote: remote,
      ),
    );

    await tester.pumpWidget(GoldenBeastApp(updateRepository: repository));
    await tester.pump(const Duration(milliseconds: 50));

    expect(find.textContaining('Nouvelle version disponible'), findsWidgets);
    expect(find.text('1 · Installer ici'), findsOneWidget);
    expect(find.text('2 · Site github.io'), findsOneWidget);
    expect(find.text('GitHub Releases (lien secondaire)'), findsOneWidget);

    final events = await repository.download(remote).toList();
    expect(events.first.progress, 0);
    expect(events.any((event) => event.progress == 0.5), isTrue);
    expect(events.last.phase, DownloadPhase.ready);
    expect(events.last.progress, 1);
  });
}
