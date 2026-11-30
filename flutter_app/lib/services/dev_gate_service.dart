// Porte d'accès à l'espace développeur de The Golden Beast.
//
// Source de vérité unique : un drapeau booléen fourni à la compilation.
// Aucun secret, jeton, mot de passe ni identifiant n'est embarqué dans le
// code : `GB_DEV` ne dit qu'une seule chose — « ce build est un build de
// développement ».
//
// ```text
// flutter run --dart-define=GB_DEV=true     # développeur uniquement
// flutter build apk --release                # membres : drapeau absent
// ```
//
// Règle de séparation : dans un build membre, l'espace développeur n'existe
// pas — ni widget, ni route, ni libellé. Un éventuel bascule local ne doit
// jamais être exposé dans un écran membre, sinon la séparation serait
// contournable.
library dev_gate_service;

/// Contrat injectable pour les tests et l'outillage.
abstract class DevGate {
  const DevGate();

  /// Vrai uniquement dans un build développeur.
  bool get isDeveloper;
}

/// Implémentation réelle, sans état mutable et sans secret.
class DevGateService implements DevGate {
  const DevGateService({bool? override}) : _override = override;

  /// `--dart-define=GB_DEV=true` (ou `=1`) active l'espace développeur.
  static const String dartDefineName = 'GB_DEV';

  /// Route nommée réservée aux développeurs (navigation nommée optionnelle).
  static const String adminRouteName = '/admin';

  /// Injection de test / outillage. Ne jamais exposer dans l'interface membre.
  /// `null` : la décision vient exclusivement du drapeau de compilation.
  final bool? _override;

  static const bool _compiledDeveloper =
      bool.fromEnvironment(dartDefineName) ||
      String.fromEnvironment(dartDefineName) == '1';

  @override
  bool get isDeveloper => _override ?? _compiledDeveloper;

  /// Décision de routage unique, à utiliser pour la route `/admin` et
  /// pour l'onglet Admin (voir contrat de câblage dans le compte rendu).
  bool allowsDeveloperRoute(String routeName) =>
      isDeveloper && routeName == adminRouteName;

  @override
  String toString() => 'DevGateService(isDeveloper: $isDeveloper)';
}
