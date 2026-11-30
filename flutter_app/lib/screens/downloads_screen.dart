import 'package:flutter/material.dart';

import '../config/app_config.dart';
import '../services/offline_asset_service.dart';
import '../services/update_scope.dart';
import '../theme/app_theme.dart';

class DownloadsScreen extends StatelessWidget {
  const DownloadsScreen({super.key});

  Future<void> _open(BuildContext context, String url) async {
    try {
      await UpdateRepositoryProvider.of(context).openExternal(url);
    } catch (error) {
      if (!context.mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Ouverture impossible : $error')),
      );
    }
  }

  @override
  Widget build(BuildContext context) {
    const offline = OfflineAssetService();
    final releases = offline.installables();
    final sourceOnly = offline.sourceOnlyTags();

    return Scaffold(
      appBar: AppBar(title: const Text('Téléchargements')),
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(20),
          children: <Widget>[
            Text(
              'Releases installables (miroir local)',
              style: Theme.of(context).textTheme.titleMedium?.copyWith(
                    color: AppTheme.deepGold,
                    fontWeight: FontWeight.bold,
                  ),
            ),
            const SizedBox(height: 10),
            ...releases.map(
              (release) => Card(
                child: ListTile(
                  leading: const Icon(Icons.android, color: AppTheme.gold),
                  title: Text('${release.label} · ${release.tag}'),
                  subtitle: Text(
                    release.sha256.isEmpty
                        ? 'Aucun SHA-256 publié'
                        : 'SHA-256 vérifié · ${release.size} octets',
                  ),
                  trailing: IconButton(
                    tooltip: 'Ouvrir la release',
                    icon: const Icon(Icons.open_in_new),
                    onPressed: () => _open(context, release.url),
                  ),
                ),
              ),
            ),
            const SizedBox(height: 16),
            FilledButton.icon(
              onPressed: () => _open(context, AppConfig.downloadsSiteUrl),
              icon: const Icon(Icons.public),
              label: const Text('Page github.io — téléchargements'),
            ),
            const SizedBox(height: 8),
            OutlinedButton.icon(
              onPressed: () => _open(context, AppConfig.releasesLatestUrl),
              icon: const Icon(Icons.code),
              label: const Text('GitHub Releases (dernière version)'),
            ),
            const SizedBox(height: 20),
            Text(
              'Sources uniquement (aucun APK publié) : ${sourceOnly.join(', ')}',
              style: Theme.of(context).textTheme.bodySmall,
            ),
          ],
        ),
      ),
    );
  }
}
