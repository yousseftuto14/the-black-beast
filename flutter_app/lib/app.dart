import 'dart:async';

import 'package:flutter/material.dart';

import 'models/update_state.dart';
import 'models/version_info.dart';
import 'screens/admin_screen.dart';
import 'screens/arenas_screen.dart';
import 'screens/decks_screen.dart';
import 'screens/downloads_screen.dart';
import 'screens/home_screen.dart';
import 'screens/settings_screen.dart';
import 'screens/tournaments_screen.dart';
import 'screens/updates_screen.dart';
import 'services/dev_gate_service.dart';
import 'services/maintenance_service.dart';
import 'services/update_scope.dart';
import 'services/update_service.dart';
import 'theme/app_theme.dart';

/// Racine de l'application The Golden Beast.
///
/// Deux portes sont câblées ici, aucune n'est exposed aux membres :
///  - [DevGateService] : espace développeur (drapeau de compilation `GB_DEV`) ;
///  - [MaintenanceGate] : verrou mondial piloté par le propriétaire.
class GoldenBeastApp extends StatefulWidget {
  const GoldenBeastApp({super.key, this.updateRepository});

  /// Injection optionnelle (tests). En production, le scope crée un
  /// [UpdateService] réel et le referme à la destruction de l'arbre.
  final UpdateRepository? updateRepository;

  @override
  State<GoldenBeastApp> createState() => _GoldenBeastAppState();
}

class _GoldenBeastAppState extends State<GoldenBeastApp> {
  static const DevGate _gate = DevGateService();

  final MaintenanceService _maintenance = MaintenanceService();

  @override
  void initState() {
    super.initState();
    unawaited(_maintenance.initialize());
  }

  @override
  void dispose() {
    _maintenance.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => ValueListenableBuilder<ThemeMode>(
        valueListenable: ThemePreference.notifier,
        builder: (context, mode, _) => MaterialApp(
          title: 'The Golden Beast',
          debugShowCheckedModeBanner: false,
          theme: AppTheme.light(),
          darkTheme: AppTheme.dark(),
          themeMode: mode,
          home: UpdateRepositoryScope(
            repository: widget.updateRepository,
            child: Builder(
              builder: (context) => MaintenanceGate(
                listenable: _maintenance.state,
                isOwner: _gate.isDeveloper,
                child: MainShell(
                  repository: UpdateRepositoryProvider.of(context),
                  maintenance: _maintenance,
                  isDeveloper: _gate.isDeveloper,
                ),
              ),
            ),
          ),
        ),
      );
}

class MainShell extends StatefulWidget {
  const MainShell({
    super.key,
    required this.repository,
    required this.maintenance,
    required this.isDeveloper,
  });

  final UpdateRepository repository;
  final MaintenanceService maintenance;
  final bool isDeveloper;

  @override
  State<MainShell> createState() => _MainShellState();
}

class _MainShellState extends State<MainShell> {
  int _index = 0;
  UpdateSnapshot _snapshot = UpdateSnapshot(
    availability: UpdateAvailability.checking,
    local: VersionInfo.fromManifest(),
  );

  /// Pages membres. L'espace développeur est ajouté conditionnellement.
  List<Widget> get _pages => <Widget>[
        HomeScreen(snapshot: _snapshot, onRetry: _check),
        UpdatesScreen(snapshot: _snapshot, onRetry: _check),
        const DownloadsScreen(),
        const DecksScreen(),
        ArenasScreen(),
        TournamentsScreen(),
        SettingsScreen(onOpenUpdates: () => setState(() => _index = 1)),
        if (widget.isDeveloper)
          AdminScreen(
            devToolsEnabled: widget.isDeveloper,
            service: widget.maintenance,
          ),
      ];

  List<NavigationDestination> get _destinations => <NavigationDestination>[
        const NavigationDestination(
          icon: Icon(Icons.home_outlined),
          selectedIcon: Icon(Icons.home),
          label: 'Accueil',
        ),
        const NavigationDestination(
          icon: Icon(Icons.system_update_alt_outlined),
          selectedIcon: Icon(Icons.system_update_alt),
          label: 'Mises à jour',
        ),
        const NavigationDestination(
          icon: Icon(Icons.download_outlined),
          selectedIcon: Icon(Icons.download),
          label: 'Téléchargements',
        ),
        const NavigationDestination(
          icon: Icon(Icons.style_outlined),
          selectedIcon: Icon(Icons.style),
          label: 'Decks',
        ),
        const NavigationDestination(
          icon: Icon(Icons.sports_esports_outlined),
          selectedIcon: Icon(Icons.sports_esports),
          label: 'Arènes',
        ),
        const NavigationDestination(
          icon: Icon(Icons.emoji_events_outlined),
          selectedIcon: Icon(Icons.emoji_events),
          label: 'Tournois',
        ),
        const NavigationDestination(
          icon: Icon(Icons.settings_outlined),
          selectedIcon: Icon(Icons.settings),
          label: 'Réglages',
        ),
        if (widget.isDeveloper)
          const NavigationDestination(
            icon: Icon(Icons.admin_panel_settings_outlined),
            selectedIcon: Icon(Icons.admin_panel_settings),
            label: 'Admin',
          ),
      ];

  @override
  void initState() {
    super.initState();
    _check();
  }

  Future<void> _check() async {
    if (!mounted) return;
    setState(() {
      _snapshot = UpdateSnapshot(
        availability: UpdateAvailability.checking,
        local: _snapshot.local,
      );
    });
    final next = await widget.repository.check();
    if (!mounted) return;
    setState(() => _snapshot = next);
  }

  @override
  Widget build(BuildContext context) {
    final pages = _pages;
    final destinations = _destinations;
    return Scaffold(
      body: IndexedStack(index: _index < pages.length ? _index : 0, children: pages),
      bottomNavigationBar: NavigationBar(
        selectedIndex: _index < destinations.length ? _index : 0,
        onDestinationSelected: (index) => setState(() => _index = index),
        destinations: destinations,
      ),
    );
  }
}
