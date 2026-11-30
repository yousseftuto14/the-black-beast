import 'package:flutter/widgets.dart';

import '../services/dev_gate_service.dart';

/// Rend [child] uniquement dans un build développeur.
///
/// Pour un membre, l'espace développeur n'existe pas : par défaut ce widget
/// ne rend **rien** (`SizedBox.shrink()`), donc aucun libellé, bouton ou
/// icône ne peut apparaître dans l'interface membre.
///
/// [lockedPlaceholder] ne doit être utilisé que sur une route elle-même
/// réservée aux développeurs, et ne jamais contenir de texte « développeur »
/// susceptible d'atteindre l'interface membre.
class DeveloperOnly extends StatelessWidget {
  const DeveloperOnly({
    super.key,
    required this.child,
    this.gate = const DevGateService(),
    this.lockedPlaceholder = const SizedBox.shrink(),
  });

  /// Contenu réservé aux développeurs.
  final Widget child;

  /// Porte consultée ; injectable pour les tests.
  final DevGate gate;

  /// Affiché à la place de [child] quand la porte est fermée (rien par défaut).
  final Widget lockedPlaceholder;

  @override
  Widget build(BuildContext context) =>
      gate.isDeveloper ? child : lockedPlaceholder;
}
