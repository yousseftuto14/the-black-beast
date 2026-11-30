import 'package:flutter/foundation.dart';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../models/maintenance_state.dart';
import '../services/maintenance_service.dart';

/// Point de verrouillage des membres, à installer dans `app.dart` AUTOUR du
/// shell principal (et non dans un écran membre), par exemple :
///
/// ```dart
/// MaintenanceGate(
///   listenable: maintenanceService.state,
///   isOwner: isOwner, // fourni par le parent, jamais déduit du profil
///   child: MainShell(repository: repository),
/// )
/// ```
///
/// Règle `isOwner` (documentée pour le câblage parent) :
/// - `true` (propriétaire) : accès intégral, même si `enabled` est vrai,
///   tant que `ownerBypass` est vrai dans le manifeste ;
/// - `false` (membre) : verrouillage plein écran dès que `enabled` est vrai,
///   partout dans le monde, jusqu'à désactivation par le propriétaire.
///
/// Aucun outil développeur n'est exposé ici : le verrou ne contient que le
/// libellé de maintenance et son état de vérification.
class MaintenanceGate extends StatelessWidget {
  const MaintenanceGate({
    super.key,
    required this.listenable,
    required this.isOwner,
    required this.child,
  });

  final ValueListenable<MaintenanceSnapshot> listenable;
  final bool isOwner;
  final Widget child;

  @override
  Widget build(BuildContext context) => ValueListenableBuilder<MaintenanceSnapshot>(
        valueListenable: listenable,
        builder: (context, snapshot, _) => snapshot.state.shouldLock(
          isOwner: isOwner,
        )
            ? MaintenanceLockScreen(snapshot: snapshot)
            : child,
      );
}

/// Écran de blocage plein écran des membres pendant la maintenance.
class MaintenanceLockScreen extends StatelessWidget {
  const MaintenanceLockScreen({super.key, required this.snapshot});

  final MaintenanceSnapshot snapshot;

  @override
  Widget build(BuildContext context) {
    final message = MaintenanceState.safeMessage(snapshot.state.message);
    final theme = Theme.of(context);

    return Scaffold(
      body: SafeArea(
        child: Center(
          child: SingleChildScrollView(
            padding: const EdgeInsets.all(32),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: <Widget>[
                Icon(Icons.construction,
                    size: 72, color: theme.colorScheme.primary),
                const SizedBox(height: 20),
                Text(
                  'The Golden Beast',
                  textAlign: TextAlign.center,
                  style: theme.textTheme.headlineMedium
                      ?.copyWith(fontWeight: FontWeight.bold),
                ),
                const SizedBox(height: 12),
                Text(
                  message,
                  textAlign: TextAlign.center,
                  style: theme.textTheme.titleMedium,
                ),
                const SizedBox(height: 24),
                const Text(
                  'Accès verrouillé pour les membres. Le propriétaire '
                  'terminera la maintenance et rétablira l’accès.',
                  textAlign: TextAlign.center,
                ),
                const SizedBox(height: 12),
                Text(
                  snapshot.errorMessage ?? snapshot.sourceLabel,
                  textAlign: TextAlign.center,
                  style: theme.textTheme.bodySmall,
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

/// Espace développeur du propriétaire : contrôle local de la maintenance.
///
/// Cet écran est FERMÉ PAR DÉFAULT (`devToolsEnabled = false`) : aucun outil
/// développeur n'est exposé aux membres. Câblage parent attendu :
///
/// ```dart
/// AdminScreen(
///   devToolsEnabled: isOwner && devSpaceUnlocked,
///   service: maintenanceService,
/// )
/// ```
///
/// Le propriétaire garde un accès intégral via `MaintenanceState.ownerBypass`
/// et `MaintenanceGate(isOwner: true)`. Le JSON affiché est à publier dans le
/// manifeste GitHub par le parent pour verrouiller les autres appareils.
class AdminScreen extends StatefulWidget {
  const AdminScreen({
    super.key,
    this.devToolsEnabled = false,
    this.service,
  });

  /// Flag de gate fourni par le parent. Jamais activé depuis un écran membre.
  final bool devToolsEnabled;

  /// Service injecté (recommandé) pour partager l'état avec `MaintenanceGate`.
  final MaintenanceService? service;

  @override
  State<AdminScreen> createState() => _AdminScreenState();
}

class _AdminScreenState extends State<AdminScreen> {
  MaintenanceService? _service;
  bool _ownsService = false;
  bool _busy = false;
  String? _info;
  late final TextEditingController _messageController;

  @override
  void initState() {
    super.initState();
    _messageController = TextEditingController(
      text: MaintenanceState.defaultMessage,
    );
    if (widget.devToolsEnabled) {
      _attach(widget.service);
    }
  }

  void _attach(MaintenanceService? injected) {
    if (_service != null) return;
    if (injected != null) {
      _service = injected;
    } else {
      _service = MaintenanceService();
      _ownsService = true;
    }
    _messageController.text = _service!.state.value.state.message;
    _service!.initialize();
  }

  @override
  void didUpdateWidget(covariant AdminScreen oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (widget.devToolsEnabled && _service == null) {
      _attach(widget.service);
    }
  }

  @override
  void dispose() {
    _messageController.dispose();
    if (_ownsService) _service?.dispose();
    super.dispose();
  }

  String? _messageWarning(String raw) {
    if (raw.trim().isEmpty) {
      return 'Message vide : le libellé par défaut sera utilisé.';
    }
    if (RegExp('youssef', caseSensitive: false).hasMatch(raw)) {
      return 'Le nom du profil est remplacé par « The Golden Beast ».';
    }
    return null;
  }

  Future<void> _apply(
    MaintenanceService service, {
    required bool enabled,
  }) async {
    setState(() => _busy = true);
    try {
      await service.setMaintenance(
        enabled: enabled,
        message: _messageController.text,
      );
      if (!mounted) return;
      setState(() => _info = enabled
          ? 'Maintenance activée sur cet appareil. Publiez le JSON ci-dessous '
              'pour verrouiller les membres.'
          : 'Maintenance désactivée sur cet appareil. Publiez le JSON '
              'ci-dessous pour rétablir l’accès aux membres.');
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _copyJson(MaintenanceService service) async {
    await Clipboard.setData(ClipboardData(text: service.exportJson()));
    if (!mounted) return;
    setState(() => _info = 'JSON copié : à publier par le parent dans le '
        'manifeste GitHub (aucun Render).');
  }

  Future<void> _clearOverride(MaintenanceService service) async {
    setState(() => _busy = true);
    try {
      await service.clearOwnerOverride();
      if (!mounted) return;
      setState(() {
        _messageController.text = service.state.value.state.message;
        _info = 'Override local supprimé : retour au manifeste GitHub.';
      });
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    if (!widget.devToolsEnabled || _service == null) {
      return const _ReservedAdminView();
    }
    final service = _service!;
    final theme = Theme.of(context);

    return Scaffold(
      appBar: AppBar(title: const Text('Espace développeur — Maintenance')),
      body: ValueListenableBuilder<MaintenanceSnapshot>(
        valueListenable: service.state,
        builder: (context, snapshot, _) {
          final warning = _messageWarning(_messageController.text);
          return SafeArea(
            child: SingleChildScrollView(
              padding: const EdgeInsets.all(20),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: <Widget>[
                  Card(
                    child: Padding(
                      padding: const EdgeInsets.all(16),
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: <Widget>[
                          Text('État : ${snapshot.sourceLabel}',
                              style: theme.textTheme.titleMedium),
                          const SizedBox(height: 6),
                          Text('Maintenance active : '
                              '${snapshot.state.enabled ? 'OUI' : 'NON'}'),
                          if (snapshot.fetchedAt != null)
                            Text('Vérifié le : ${snapshot.fetchedAt}'),
                          if (snapshot.errorMessage != null)
                            Padding(
                              padding: const EdgeInsets.only(top: 8),
                              child: Text(
                                snapshot.errorMessage!,
                                style: TextStyle(color: theme.colorScheme.error),
                              ),
                            ),
                        ],
                      ),
                    ),
                  ),
                  const SizedBox(height: 12),
                  SwitchListTile(
                    title: const Text('Maintenance (ACTIVER / DÉSACTIVER)'),
                    subtitle: const Text(
                      'Verrouille tous les membres ; le propriétaire garde '
                      'un accès intégral.',
                    ),
                    value: snapshot.state.enabled,
                    onChanged: _busy
                        ? null
                        : (value) => _apply(service, enabled: value),
                  ),
                  const SizedBox(height: 12),
                  TextField(
                    controller: _messageController,
                    maxLines: 3,
                    decoration: const InputDecoration(
                      labelText: 'Message affiché aux membres',
                      border: OutlineInputBorder(),
                      hintText: MaintenanceState.defaultMessage,
                    ),
                    onChanged: (_) => setState(() {}),
                  ),
                  if (warning != null)
                    Padding(
                      padding: const EdgeInsets.only(top: 8),
                      child: Text(warning,
                          style: TextStyle(color: theme.colorScheme.error)),
                    ),
                  const SizedBox(height: 16),
                  Wrap(
                    spacing: 8,
                    runSpacing: 8,
                    children: <Widget>[
                      ElevatedButton.icon(
                        onPressed: _busy
                            ? null
                            : () =>
                                _apply(service, enabled: snapshot.state.enabled),
                        icon: const Icon(Icons.save_outlined),
                        label: const Text('Enregistrer'),
                      ),
                      OutlinedButton.icon(
                        onPressed: _busy ? null : () => _copyJson(service),
                        icon: const Icon(Icons.copy_all_outlined),
                        label: const Text('Copier le JSON à publier'),
                      ),
                      TextButton.icon(
                        onPressed: _busy ? null : () => _clearOverride(service),
                        icon: const Icon(Icons.restore_outlined),
                        label: const Text('Retirer l’override local'),
                      ),
                    ],
                  ),
                  if (_info != null)
                    Padding(
                      padding: const EdgeInsets.only(top: 12),
                      child: Text(_info!, style: theme.textTheme.bodySmall),
                    ),
                  const SizedBox(height: 20),
                  Text('Manifeste à publier (GitHub, pas de Render)',
                      style: theme.textTheme.titleMedium),
                  const SizedBox(height: 8),
                  Container(
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: theme.colorScheme.surfaceContainerHighest,
                      borderRadius: BorderRadius.circular(8),
                    ),
                    child: SelectableText(
                      service.exportJson(),
                      style: const TextStyle(fontFamily: 'monospace'),
                    ),
                  ),
                ],
              ),
            ),
          );
        },
      ),
    );
  }
}

/// Vue par défaut : aucun outil développeur n'est exposé aux membres.
class _ReservedAdminView extends StatelessWidget {
  const _ReservedAdminView();

  @override
  Widget build(BuildContext context) => Scaffold(
        appBar: AppBar(title: const Text('Admin')),
        body: Center(
          child: Padding(
            padding: const EdgeInsets.all(24),
            child: Card(
              child: Padding(
                padding: const EdgeInsets.all(24),
                child: Column(
                  mainAxisSize: MainAxisSize.min,
                  children: <Widget>[
                    const Icon(Icons.admin_panel_settings, size: 56),
                    const SizedBox(height: 12),
                    Text(
                      'Espace réservé',
                      style: Theme.of(context).textTheme.titleLarge,
                    ),
                    const SizedBox(height: 8),
                    const Text(
                      'Aucune action d’administration n’est exposée dans '
                      'cette application locale. Aucun jeton, mot de passe '
                      'ou secret n’est embarqué.',
                      textAlign: TextAlign.center,
                    ),
                  ],
                ),
              ),
            ),
          ),
        ),
      );
}
