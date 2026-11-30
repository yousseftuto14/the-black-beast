import 'dart:async' show unawaited;

import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../config/app_config.dart';
import '../models/update_state.dart';
import '../services/update_scope.dart';
import '../theme/app_theme.dart';
import '../widgets/golden_logo.dart';

/// Préférence d'apparence, stockée uniquement sur l'appareil.
///
/// Aucun serveur, aucun compte, aucune fonction réservée : un réglage membre
/// ordinaire. Le parent doit brancher [notifier] sur `MaterialApp.themeMode`
/// (voir contrat de câblage dans le compte rendu).
class ThemePreference {
  const ThemePreference._();

  static const String _prefKey = 'gb_theme_mode';

  static final ValueNotifier<ThemeMode> notifier =
      ValueNotifier<ThemeMode>(ThemeMode.system);

  /// Lit la préférence locale au démarrage (ou à l'ouverture des réglages).
  static Future<void> load() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      notifier.value =
          _modeFromKey(prefs.getString(_prefKey)) ?? ThemeMode.system;
    } catch (_) {
      // Stockage indisponible : on reste sur le thème du système.
    }
  }

  static Future<void> set(ThemeMode mode) async {
    notifier.value = mode;
    try {
      final prefs = await SharedPreferences.getInstance();
      await prefs.setString(_prefKey, _keyFromMode(mode));
    } catch (_) {
      // Changement conservé pour la session même si l'écriture échoue.
    }
  }

  static ThemeMode? _modeFromKey(String? key) => switch (key) {
        'light' => ThemeMode.light,
        'dark' => ThemeMode.dark,
        'system' => ThemeMode.system,
        _ => null,
      };

  static String _keyFromMode(ThemeMode mode) => switch (mode) {
        ThemeMode.light => 'light',
        ThemeMode.dark => 'dark',
        ThemeMode.system => 'system',
      };
}

/// Écran de réglages membre : apparence, vérification de mise à jour,
/// à propos. Aucune fonction, aucun libellé et aucune route réservée.
class SettingsScreen extends StatefulWidget {
  const SettingsScreen({super.key, this.onOpenUpdates});

  /// Le parent peut fournir un callback vers l'onglet « Mises à jour ».
  /// Sans callback, le résultat de la vérification reste affiché ici.
  final VoidCallback? onOpenUpdates;

  @override
  State<SettingsScreen> createState() => _SettingsScreenState();
}

class _SettingsScreenState extends State<SettingsScreen> {
  bool _checking = false;
  UpdateSnapshot? _lastCheck;
  String? _checkError;

  @override
  void initState() {
    super.initState();
    unawaited(ThemePreference.load());
  }

  Future<void> _checkUpdates() async {
    if (_checking) return;
    setState(() {
      _checking = true;
      _checkError = null;
    });
    try {
      final snapshot = await UpdateRepositoryProvider.of(context).check();
      if (!mounted) return;
      setState(() {
        _checking = false;
        _lastCheck = snapshot;
      });
    } catch (error) {
      if (!mounted) return;
      setState(() {
        _checking = false;
        _checkError = '$error';
      });
    }
  }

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
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(title: const Text('Réglages')),
        body: SafeArea(
          child: ListView(
            padding: const EdgeInsets.all(20),
            children: <Widget>[
              _appearanceCard(),
              const SizedBox(height: 14),
              _updateCard(context),
              const SizedBox(height: 14),
              _aboutCard(context),
            ],
          ),
        ),
      );

  Widget _appearanceCard() => Card(
        child: Padding(
          padding: const EdgeInsets.fromLTRB(12, 8, 12, 8),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: <Widget>[
              ListTile(
                leading:
                    Icon(Icons.palette_outlined, color: AppTheme.goldText(context)),
                title: const Text('Apparence'),
                subtitle: const Text('Clair, sombre ou thème du système'),
              ),
              ValueListenableBuilder<ThemeMode>(
                valueListenable: ThemePreference.notifier,
                builder: (context, mode, _) => Column(
                  children: <Widget>[
                    for (final choice in ThemeMode.values)
                      RadioListTile<ThemeMode>(
                        value: choice,
                        groupValue: mode,
                        title: Text(_themeLabel(choice)),
                        onChanged: (value) {
                          if (value != null) {
                            unawaited(ThemePreference.set(value));
                          }
                        },
                      ),
                  ],
                ),
              ),
            ],
          ),
        ),
      );

  String _themeLabel(ThemeMode mode) => switch (mode) {
        ThemeMode.system => 'Thème du système',
        ThemeMode.light => 'Clair',
        ThemeMode.dark => 'Sombre',
      };

  Widget _updateCard(BuildContext context) => Card(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: <Widget>[
            ListTile(
              leading: Icon(Icons.system_update_alt_outlined,
                  color: AppTheme.goldText(context)),
              title: const Text('Vérifier les mises à jour'),
              subtitle: Text(_updateStatus()),
              trailing: _checking
                  ? const SizedBox(
                      width: 20,
                      height: 20,
                      child: CircularProgressIndicator(strokeWidth: 2),
                    )
                  : const Icon(Icons.refresh),
              onTap: _checking ? null : _checkUpdates,
            ),
            if (_checkError != null && _checkError!.isNotEmpty)
              Padding(
                padding: const EdgeInsets.fromLTRB(20, 0, 20, 12),
                child: Text(
                  _checkError!,
                  style: const TextStyle(color: Colors.red),
                ),
              ),
            if (widget.onOpenUpdates != null)
              Align(
                alignment: Alignment.centerLeft,
                child: TextButton(
                  onPressed: widget.onOpenUpdates,
                  child: const Text('Voir la page Mises à jour'),
                ),
              ),
          ],
        ),
      );

  String _updateStatus() {
    if (_checking) return 'Vérification en cours…';
    if (_checkError != null) return 'Vérification impossible.';
    final snapshot = _lastCheck;
    if (snapshot == null) return 'Appuyez pour comparer avec GitHub Releases.';
    switch (snapshot.availability) {
      case UpdateAvailability.checking:
        return 'Vérification en cours…';
      case UpdateAvailability.upToDate:
        return 'À jour — ${snapshot.local.displayVersion}';
      case UpdateAvailability.available:
        return 'Nouvelle version : ${snapshot.displayedRemote.displayVersion}';
      case UpdateAvailability.offline:
        return 'Hors ligne — version locale affichée';
      case UpdateAvailability.error:
        return snapshot.message ?? 'Vérification impossible.';
    }
  }

  Widget _aboutCard(BuildContext context) => Card(
        child: Padding(
          padding: const EdgeInsets.all(16),
          child: Column(
            children: <Widget>[
              const GoldenBeastLogo(size: 72),
              const SizedBox(height: 10),
              Text(
                AppConfig.appName,
                style: Theme.of(context).textTheme.titleLarge?.copyWith(
                      color: AppTheme.goldText(context),
                      fontWeight: FontWeight.bold,
                    ),
              ),
              const SizedBox(height: 6),
              const Text(
                'Companion Clash Royale local et autonome : decks, noms de '
                'cartes en français et mises à jour vérifiées.',
                textAlign: TextAlign.center,
              ),
              const SizedBox(height: 8),
              Text(
                'Version ${AppConfig.appVersion} · build ${AppConfig.appBuild} · ${AppConfig.noticeId}',
                textAlign: TextAlign.center,
                style: Theme.of(context).textTheme.bodySmall,
              ),
              const Divider(height: 24),
              ListTile(
                leading: const Icon(Icons.public),
                title: const Text('Site dédié'),
                subtitle: const Text(AppConfig.dedicatedSiteUrl),
                onTap: () => _open(context, AppConfig.dedicatedSiteUrl),
              ),
              ListTile(
                leading: const Icon(Icons.download),
                title: const Text('Téléchargements'),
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
