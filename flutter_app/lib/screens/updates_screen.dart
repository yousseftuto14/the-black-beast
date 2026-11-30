import 'package:flutter/material.dart';

import '../models/update_state.dart';
import '../services/offline_asset_service.dart';
import '../theme/app_theme.dart';
import '../widgets/update_panel.dart';

class UpdatesScreen extends StatelessWidget {
  const UpdatesScreen({super.key, this.snapshot, this.onRetry});

  final UpdateSnapshot? snapshot;
  final VoidCallback? onRetry;

  @override
  Widget build(BuildContext context) {
    const offline = OfflineAssetService();
    final current = snapshot ?? UpdateSnapshot(
          availability: UpdateAvailability.checking,
          local: offline.localVersion(),
        );

    return Scaffold(
      appBar: AppBar(title: const Text('Mises à jour')),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(20),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: <Widget>[
              Text(
                'Mise à jour native vérifiée',
                style: Theme.of(context).textTheme.titleLarge?.copyWith(
                      color: AppTheme.deepGold,
                      fontWeight: FontWeight.bold,
                    ),
              ),
              const SizedBox(height: 8),
              const Text(
                'La version est comparée entre l’APK installé et la dernière '
                'release GitHub. Le téléchargement est vérifié (taille + '
                'SHA-256) avant installation.',
              ),
              const SizedBox(height: 16),
              UpdatePanel(snapshot: current, onRetry: onRetry),
              const SizedBox(height: 16),
              const Card(
                child: Padding(
                  padding: EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: <Widget>[
                      Text(
                        'Les deux options',
                        style: TextStyle(fontWeight: FontWeight.bold),
                      ),
                      SizedBox(height: 8),
                      Text('1 · Installer ici : téléchargement direct dans '
                          'l’application, progression réelle de 0 à 100 %, '
                          'vérification d’intégrité puis installation Android.'),
                      SizedBox(height: 6),
                      Text('2 · GitHub / github.io : ouverture de la release '
                          'officielle ou de la page de téléchargements, '
                          'sans aucun serveur intermédiaire.'),
                    ],
                  ),
                ),
              ),
              const SizedBox(height: 12),
              Text(
                'noticeId local : ${current.local.noticeId}',
                style: Theme.of(context).textTheme.bodySmall,
              ),
            ],
          ),
        ),
      ),
    );
  }
}
