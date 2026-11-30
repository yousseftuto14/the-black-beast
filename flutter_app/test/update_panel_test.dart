import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:the_golden_beast/models/update_state.dart';
import 'package:the_golden_beast/models/version_info.dart';
import 'package:the_golden_beast/services/update_scope.dart';
import 'package:the_golden_beast/services/update_service.dart';
import 'package:the_golden_beast/widgets/update_panel.dart';

/// Dépôt factice : aucun réseau, aucun canal natif ; les ouvertures sont comptées.
class RecordingUpdateRepository implements UpdateRepository {
  RecordingUpdateRepository(this.snapshot);

  final UpdateSnapshot snapshot;
  final List<String> opened = <String>[];

  @override
  Future<UpdateSnapshot> check() async => snapshot;

  @override
  Stream<DownloadEvent> download(VersionInfo info) async* {
    yield const DownloadEvent(
      DownloadPhase.failed,
      0,
      message: 'réseau indisponible',
    );
  }

  @override
  Future<void> install(String filePath) async {}

  @override
  Future<void> openExternal(String url) async => opened.add(url);

  @override
  void dispose() {}
}

Widget _wrap(UpdateRepository repository, UpdateSnapshot snapshot) => MaterialApp(
      home: Scaffold(
        body: UpdateRepositoryScope(
          repository: repository,
          child: UpdatePanel(snapshot: snapshot),
        ),
      ),
    );

UpdateSnapshot _snapshot(UpdateAvailability availability) => UpdateSnapshot(
      availability: availability,
      local: VersionInfo.fromManifest(),
      remote: VersionInfo.fromManifest(),
      message: 'GitHub Releases injoignable',
    );

void main() {
  testWidgets('deux choix explicites quand une version est disponible', (tester) async {
    final local = VersionInfo.fromManifest();
    const remote = VersionInfo(
      version: '2.4.0',
      build: 120,
      tag: 'v2.4.0-b120',
      noticeId: '',
      apkUrl: 'https://example.invalid/app.apk',
      apkSha256: '',
      apkSize: 0,
      githubUrl: 'https://example.invalid/release',
      downloadsUrl: 'https://example.invalid/downloads',
      releaseNotes: '',
    );
    final snapshot = UpdateSnapshot(
      availability: UpdateAvailability.available,
      local: local,
      remote: remote,
    );
    final repository = RecordingUpdateRepository(snapshot);

    await tester.pumpWidget(_wrap(repository, snapshot));
    await tester.pump(const Duration(milliseconds: 50));

    expect(find.textContaining('Nouvelle version disponible'), findsOneWidget);
    expect(find.textContaining('1 ·'), findsOneWidget);
    expect(find.textContaining('2 ·'), findsOneWidget);
    expect(find.textContaining('Installer ici'), findsOneWidget);
    // Le libellé exact de l'option 2 évolue selon les lots (GitHub / github.io) :
    // seul le nombre de choix et l'absence d'ouverture automatique sont figés.
    expect(repository.opened, isEmpty);
  });

  testWidgets('erreur : aucun repli automatique vers le site', (tester) async {
    final snapshot = _snapshot(UpdateAvailability.error);
    final repository = RecordingUpdateRepository(snapshot);

    await tester.pumpWidget(_wrap(repository, snapshot));
    await tester.pump(const Duration(milliseconds: 50));

    expect(find.textContaining('Vérification impossible'), findsOneWidget);
    expect(find.textContaining('Réessayer'), findsOneWidget);
    expect(find.textContaining('Installer ici'), findsNothing);
    await tester.pump(const Duration(milliseconds: 100));
    expect(repository.opened, isEmpty);
  });

  testWidgets('hors ligne : aucun repli automatique vers le site', (tester) async {
    final snapshot = _snapshot(UpdateAvailability.offline);
    final repository = RecordingUpdateRepository(snapshot);

    await tester.pumpWidget(_wrap(repository, snapshot));
    await tester.pump(const Duration(milliseconds: 50));

    expect(find.textContaining('Hors ligne'), findsOneWidget);
    expect(find.textContaining('Réessayer'), findsOneWidget);
    await tester.pump(const Duration(milliseconds: 100));
    expect(repository.opened, isEmpty);
  });
}
