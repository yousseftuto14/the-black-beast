import 'package:flutter/material.dart';

import '../models/update_state.dart';
import '../services/offline_asset_service.dart';
import '../theme/app_theme.dart';
import '../widgets/golden_logo.dart';
import '../widgets/update_panel.dart';

class HomeScreen extends StatelessWidget {
  const HomeScreen({super.key, this.snapshot, this.onRetry});

  final UpdateSnapshot? snapshot;
  final VoidCallback? onRetry;

  @override
  Widget build(BuildContext context) {
    const offline = OfflineAssetService();
    final cards = offline.featuredCards();
    final current = snapshot ?? UpdateSnapshot(
          availability: UpdateAvailability.checking,
          local: offline.localVersion(),
        );

    return Scaffold(
      appBar: AppBar(
        title: const Text('The Golden Beast'),
        actions: <Widget>[
          IconButton(
            tooltip: 'Actualiser les mises à jour',
            icon: const Icon(Icons.refresh),
            onPressed: onRetry,
          ),
        ],
      ),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(20),
          child: Column(
            children: <Widget>[
              const GoldenBeastLogo(size: 104),
              const SizedBox(height: 16),
              Text(
                'Bienvenue dans The Golden Beast',
                textAlign: TextAlign.center,
                style: Theme.of(context).textTheme.headlineSmall?.copyWith(
                      fontWeight: FontWeight.bold,
                      color: AppTheme.goldText(context),
                    ),
              ),
              const SizedBox(height: 6),
              Text(
                'Version installée : ${current.local.displayVersion}',
                style: Theme.of(context).textTheme.bodyMedium,
              ),
              const SizedBox(height: 20),
              UpdatePanel(snapshot: current, onRetry: onRetry),
              const SizedBox(height: 20),
              Align(
                alignment: Alignment.centerLeft,
                child: Text(
                  'Cartes à la une',
                  style: Theme.of(context).textTheme.titleMedium?.copyWith(
                        color: AppTheme.goldText(context),
                        fontWeight: FontWeight.bold,
                      ),
                ),
              ),
              const SizedBox(height: 8),
              Wrap(
                spacing: 8,
                runSpacing: 8,
                children: cards
                    .map(
                      (card) => Chip(
                        avatar: const Icon(Icons.star,
                            size: 16, color: AppTheme.gold),
                        label: Text(card.name),
                      ),
                    )
                    .toList(growable: false),
              ),
              const SizedBox(height: 12),
              Text(
                'Application locale et autonome — aucun serveur externe requis.',
                textAlign: TextAlign.center,
                style: Theme.of(context).textTheme.bodySmall,
              ),
            ],
          ),
        ),
      ),
    );
  }
}
