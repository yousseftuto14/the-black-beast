import 'package:flutter/widgets.dart';

import 'update_service.dart';

/// Fournit le dépôt d'update à tout l'arbre de l'application.
///
/// Un dépôt par défaut est créé et refermé par le scope ; les tests peuvent
/// en injecter un faux sans toucher au réseau ni au canal natif.
class UpdateRepositoryScope extends StatefulWidget {
  const UpdateRepositoryScope({
    super.key,
    this.repository,
    required this.child,
  });

  final UpdateRepository? repository;
  final Widget child;

  @override
  State<UpdateRepositoryScope> createState() => _UpdateRepositoryScopeState();
}

class _UpdateRepositoryScopeState extends State<UpdateRepositoryScope> {
  UpdateRepository? _owned;

  UpdateRepository get _repository {
    final injected = widget.repository;
    if (injected != null) return injected;
    return _owned ??= UpdateService();
  }

  @override
  void dispose() {
    _owned?.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) => UpdateRepositoryProvider(
        repository: _repository,
        child: widget.child,
      );
}

class UpdateRepositoryProvider extends InheritedWidget {
  const UpdateRepositoryProvider({
    super.key,
    required this.repository,
    required super.child,
  });

  final UpdateRepository repository;

  static UpdateRepository of(BuildContext context) {
    final provider =
        context.dependOnInheritedWidgetOfExactType<UpdateRepositoryProvider>();
    assert(provider != null, 'UpdateRepositoryProvider absent de l’arbre');
    return provider!.repository;
  }

  @override
  bool updateShouldNotify(UpdateRepositoryProvider oldWidget) =>
      oldWidget.repository != repository;
}
