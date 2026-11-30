import 'version_info.dart';

/// État de la vérification de version (libellé honnête, jamais optimiste).
enum UpdateAvailability {
  checking,
  upToDate,
  available,
  offline,
  error,
}

/// Phase du téléchargement / de l'installation natifs.
enum DownloadPhase {
  idle,
  downloading,
  verifying,
  ready,
  installing,
  installed,
  failed,
}

class UpdateSnapshot {
  const UpdateSnapshot({
    required this.availability,
    required this.local,
    this.remote,
    this.message,
  });

  final UpdateAvailability availability;
  final VersionInfo local;
  final VersionInfo? remote;
  final String? message;

  bool get isAvailable => availability == UpdateAvailability.available;

  /// Version à afficher comme « disponible » (jamais la locale par défaut).
  VersionInfo get displayedRemote => remote ?? local;
}

class DownloadEvent {
  const DownloadEvent(
    this.phase,
    this.progress, {
    this.message,
  });

  final DownloadPhase phase;
  /// Progression réelle dans [0, 1]. 1 = octets reçus / taille annoncée.
  final double progress;
  final String? message;

  int get percent => (progress.clamp(0.0, 1.0) * 100).round();
}

extension DownloadPhaseX on DownloadPhase {
  /// Vrai pendant une opération en cours : aucun nouveau flux ne doit démarrer.
  bool get isBusy => this == DownloadPhase.downloading ||
      this == DownloadPhase.verifying ||
      this == DownloadPhase.installing;
}
