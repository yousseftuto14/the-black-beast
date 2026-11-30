import 'package:flutter/material.dart';

import '../config/app_config.dart';
import '../services/offline_asset_service.dart';
import '../services/update_scope.dart';
import '../theme/app_theme.dart';
import '../widgets/golden_logo.dart';

class AboutScreen extends StatelessWidget {
  const AboutScreen({super.key});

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
    final cards = offline.featuredCards();

    return Scaffold(
      appBar: AppBar(title: const Text('À propos')),
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.all(20),
          children: <Widget>[
            const Center(child: GoldenBeastLogo(size: 92)),
            const SizedBox(height: 12),
            Text(
              AppConfig.appName,
              textAlign: TextAlign.center,
              style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                    fontWeight: FontWeight.bold,
                    color: AppTheme.goldText(context),
                  ),
            ),
            const SizedBox(height: 8),
            const Text(
              'Companion Clash Royale local et autonome : decks intelligents, '
              'noms de cartes en français, identité dorée animée et mise à '
              'jour native vérifiée depuis GitHub Releases.',
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: 8),
            Center(
              child: Text(
                'Version ${AppConfig.appVersion} · build ${AppConfig.appBuild} · ${AppConfig.noticeId}',
                style: Theme.of(context).textTheme.bodySmall,
              ),
            ),
            const SizedBox(height: 20),
            Text(
              'Noms français des cartes',
              style: Theme.of(context).textTheme.titleMedium?.copyWith(
                    color: AppTheme.goldText(context),
                    fontWeight: FontWeight.bold,
                  ),
            ),
            const SizedBox(height: 8),
            Wrap(
              spacing: 8,
              runSpacing: 8,
              children: cards
                  .map((card) => Chip(label: Text(card.name)))
                  .toList(growable: false),
            ),
            const SizedBox(height: 20),
            ListTile(
              leading: const Icon(Icons.public),
              title: const Text('Site dédié'),
              subtitle: const Text(AppConfig.dedicatedSiteUrl),
              onTap: () => _open(context, AppConfig.dedicatedSiteUrl),
            ),
            ListTile(
              leading: const Icon(Icons.download),
              title: const Text('Téléchargements github.io'),
              subtitle: const Text(AppConfig.downloadsSiteUrl),
              onTap: () => _open(context, AppConfig.downloadsSiteUrl),
            ),
            ListTile(
              leading: const Icon(Icons.code),
              title: const Text('GitHub Releases'),
              subtitle: const Text(AppConfig.releasesLatestUrl),
              onTap: () => _open(context, AppConfig.releasesLatestUrl),
            ),
          ],
        ),
      ),
    );
  }
}
