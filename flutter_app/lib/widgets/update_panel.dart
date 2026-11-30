import 'dart:async';

import 'package:flutter/material.dart';

import '../config/app_config.dart';
import '../models/update_state.dart';
import '../models/version_info.dart';
import '../services/update_scope.dart';
import '../theme/app_theme.dart';

/// Panneau de mise à jour : état honnête + DEUX choix côte à côte.
///
/// Option 1 : téléchargement direct depuis GitHub Releases avec progression
/// réelle 0→100 %, vérification taille + SHA-256 puis installation native.
/// Option 2 : site officiel `golden-beast-downloads.html` (github.io), avec
/// GitHub Releases en lien secondaire. Aucun repli navigateur automatique.
class UpdatePanel extends StatefulWidget {
  const UpdatePanel({
    super.key,
    required this.snapshot,
    this.onRetry,
  });

  final UpdateSnapshot snapshot;
  final VoidCallback? onRetry;

  @override
  State<UpdatePanel> createState() => _UpdatePanelState();
}

class _UpdatePanelState extends State<UpdatePanel> {
  DownloadPhase _phase = DownloadPhase.idle;
  double _progress = 0;
  String? _detail;
  String? _filePath;
  StreamSubscription<DownloadEvent>? _subscription;

  @override
  void dispose() {
    _subscription?.cancel();
    super.dispose();
  }

  void _resetFlow() {
    if (!mounted) return;
    _subscription?.cancel();
    setState(() {
      _phase = DownloadPhase.idle;
      _progress = 0;
      _detail = null;
      _filePath = null;
    });
  }

  Future<void> _download(VersionInfo info) async {
    if (_phase.isBusy || _phase == DownloadPhase.ready) return;
    _subscription?.cancel();
    setState(() {
      _phase = DownloadPhase.downloading;
      _progress = 0;
      _detail = 'Connexion à GitHub Releases…';
      _filePath = null;
    });
    final repository = UpdateRepositoryProvider.of(context);
    _subscription = repository.download(info).listen(
      (event) {
        if (!mounted) return;
        setState(() {
          _phase = event.phase;
          _progress = event.progress;
          if (event.message != null) _detail = event.message;
          if (event.phase == DownloadPhase.ready) _filePath = event.message;
        });
      },
      onError: (Object error) {
        if (!mounted) return;
        setState(() {
          _phase = DownloadPhase.failed;
          _detail = 'Téléchargement échoué : $error';
        });
      },
    );
  }

  Future<void> _install() async {
    if (_phase != DownloadPhase.ready) return;
    final path = _filePath;
    if (path == null) return;
    setState(() {
      _phase = DownloadPhase.installing;
      _detail = 'Ouverture de l’installateur Android…';
    });
    try {
      await UpdateRepositoryProvider.of(context).install(path);
      if (!mounted) return;
      setState(() {
        _phase = DownloadPhase.installed;
        _detail = 'Installation lancée par le système.';
      });
    } catch (error) {
      if (!mounted) return;
      setState(() {
        _phase = DownloadPhase.failed;
        _detail = 'Installation impossible : $error';
      });
    }
  }

  Future<void> _open(String url) async {
    try {
      await UpdateRepositoryProvider.of(context).openExternal(url);
    } catch (error) {
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Ouverture impossible : $error')),
      );
    }
  }

  /// Site officiel en premier : jamais un lien `/download/app.apk` mort.
  String _siteUrl(VersionInfo info) {
    final uri = Uri.tryParse(info.downloadsUrl.trim());
    if (uri != null &&
        (uri.scheme == 'https' || uri.scheme == 'http') &&
        uri.host == 'yousseftuto14.github.io' &&
        uri.path.endsWith('golden-beast-downloads.html')) {
      return info.downloadsUrl;
    }
    return AppConfig.downloadsSiteUrl;
  }

  /// GitHub Releases en second : jamais une URL d'asset périmée.
  String _githubUrl(VersionInfo info) {
    final uri = Uri.tryParse(info.githubUrl.trim());
    if (uri != null &&
        (uri.scheme == 'https' || uri.scheme == 'http') &&
        uri.host == 'github.com' &&
        uri.path.contains('/releases')) {
      return info.githubUrl;
    }
    return AppConfig.releasesLatestUrl;
  }

  @override
  Widget build(BuildContext context) {
    final snapshot = widget.snapshot;
    return Card(
      elevation: 2,
      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(16)),
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: <Widget>[
            Row(
              children: <Widget>[
                Icon(Icons.system_update, color: AppTheme.goldText(context)),
                const SizedBox(width: 10),
                Text(
                  'Mise à jour',
                  style: Theme.of(context).textTheme.titleLarge?.copyWith(
                        color: AppTheme.goldText(context),
                        fontWeight: FontWeight.bold,
                      ),
                ),
              ],
            ),
            const SizedBox(height: 12),
            _status(context, snapshot),
            const SizedBox(height: 12),
            _progressBlock(context),
          ],
        ),
      ),
    );
  }

  Widget _status(BuildContext context, UpdateSnapshot snapshot) {
    switch (snapshot.availability) {
      case UpdateAvailability.checking:
        return const Row(
          children: <Widget>[
            SizedBox(
              width: 18,
              height: 18,
              child: CircularProgressIndicator(strokeWidth: 2),
            ),
            SizedBox(width: 10),
            Text('Vérification des mises à jour…'),
          ],
        );
      case UpdateAvailability.upToDate:
        // Aucun bandeau d'alerte ni bouton quand tout est à jour.
        return Text(
          '✅ À jour — ${snapshot.local.displayVersion}',
          style: const TextStyle(color: Colors.green, fontWeight: FontWeight.w600),
        );
      case UpdateAvailability.available:
        final remote = snapshot.displayedRemote;
        final busy = _phase.isBusy || _phase == DownloadPhase.ready;
        return Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: <Widget>[
            Text(
              '⬆ Nouvelle version disponible : ${remote.displayVersion}',
              style: TextStyle(
                color: AppTheme.goldText(context),
                fontSize: 17,
                fontWeight: FontWeight.bold,
              ),
            ),
            if (remote.releaseNotes.trim().isNotEmpty) ...<Widget>[
              const SizedBox(height: 6),
              Text(
                remote.releaseNotes,
                maxLines: 3,
                overflow: TextOverflow.ellipsis,
                style: Theme.of(context).textTheme.bodySmall,
              ),
            ],
            const SizedBox(height: 14),
            Row(
              children: <Widget>[
                Expanded(
                  child: FilledButton.icon(
                    onPressed: busy ? null : () => _download(remote),
                    icon: const Icon(Icons.download),
                    label: const Text('1 · Installer ici'),
                  ),
                ),
                const SizedBox(width: 10),
                Expanded(
                  child: OutlinedButton.icon(
                    onPressed: () => _open(_siteUrl(remote)),
                    icon: const Icon(Icons.open_in_new),
                    label: const Text('2 · Site github.io'),
                  ),
                ),
              ],
            ),
            Align(
              alignment: Alignment.centerRight,
              child: TextButton(
                onPressed: () => _open(_githubUrl(remote)),
                child: const Text('GitHub Releases (lien secondaire)'),
              ),
            ),
          ],
        );
      case UpdateAvailability.offline:
        return Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: <Widget>[
            const Text(
              '⚠ Hors ligne — version locale affichée',
              style: TextStyle(color: Colors.orange, fontWeight: FontWeight.w600),
            ),
            if (snapshot.message != null) ...<Widget>[
              const SizedBox(height: 6),
              Text(snapshot.message!,
                  style: Theme.of(context).textTheme.bodySmall),
            ],
            Align(
              alignment: Alignment.centerLeft,
              child: TextButton.icon(
                onPressed: widget.onRetry,
                icon: const Icon(Icons.refresh),
                label: const Text('Réessayer'),
              ),
            ),
          ],
        );
      case UpdateAvailability.error:
        return Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: <Widget>[
            const Text(
              '❌ Vérification impossible',
              style: TextStyle(color: Colors.red, fontWeight: FontWeight.w600),
            ),
            if (snapshot.message != null) ...<Widget>[
              const SizedBox(height: 6),
              Text(snapshot.message!,
                  style: Theme.of(context).textTheme.bodySmall),
            ],
            Align(
              alignment: Alignment.centerLeft,
              child: TextButton.icon(
                onPressed: widget.onRetry,
                icon: const Icon(Icons.refresh),
                label: const Text('Réessayer'),
              ),
            ),
          ],
        );
    }
  }

  Widget _progressBlock(BuildContext context) {
    if (_phase == DownloadPhase.idle ||
        widget.snapshot.availability != UpdateAvailability.available) {
      return const SizedBox.shrink();
    }
    final percent = (_progress.clamp(0.0, 1.0) * 100).round();
    switch (_phase) {
      case DownloadPhase.downloading:
        return Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: <Widget>[
            LinearProgressIndicator(value: _progress),
            const SizedBox(height: 6),
            Text('Téléchargement : $percent % — ${_detail ?? 'GitHub Releases'}',
                style: Theme.of(context).textTheme.bodySmall),
          ],
        );
      case DownloadPhase.verifying:
        return Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: <Widget>[
            const LinearProgressIndicator(value: 1),
            const SizedBox(height: 6),
            Text(_detail ?? 'Vérification…',
                style: Theme.of(context).textTheme.bodySmall),
          ],
        );
      case DownloadPhase.ready:
        return Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: <Widget>[
            const Text('✅ APK vérifié — 100 %',
                style: TextStyle(
                    color: Colors.green, fontWeight: FontWeight.w600)),
            const SizedBox(height: 8),
            FilledButton.icon(
              onPressed: _install,
              icon: const Icon(Icons.install_mobile),
              label: const Text('Installer maintenant'),
            ),
            TextButton(
              onPressed: _resetFlow,
              child: const Text('Annuler'),
            ),
          ],
        );
      case DownloadPhase.installing:
        return Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: <Widget>[
            const LinearProgressIndicator(),
            const SizedBox(height: 6),
            Text(_detail ?? 'Installation…'),
          ],
        );
      case DownloadPhase.installed:
        return Text(_detail ?? 'Installation lancée.',
            style: const TextStyle(color: Colors.green));
      case DownloadPhase.failed:
        return Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: <Widget>[
            Text('❌ ${_detail ?? 'Échec.'}',
                style: const TextStyle(color: Colors.red)),
            const SizedBox(height: 8),
            OutlinedButton.icon(
              onPressed: () => _download(widget.snapshot.displayedRemote),
              icon: const Icon(Icons.replay),
              label: const Text('Réessayer le téléchargement'),
            ),
          ],
        );
      case DownloadPhase.idle:
        return const SizedBox.shrink();
    }
  }
}
