import 'dart:io';

import 'package:flutter/services.dart';

/// Erreur native explicite, traduite en message lisible par l'utilisateur.
class NativeInstallException implements Exception {
  const NativeInstallException(this.code, this.message);

  final String code;
  final String message;

  @override
  String toString() => 'NativeInstallException($code): $message';
}

/// Contrat de canal natif — côté Java/Kotlin (lot séparé).
///
/// Canal : `com.youssef.the_golden_beast/install` (MethodChannel, stdout JSON).
///
/// | Méthode                  | Arguments        | Retour      | Rôle                                                      |
/// |--------------------------|------------------|-------------|-----------------------------------------------------------|
/// | `canInstallUnknownApps`  | aucun            | `bool`      | `PackageInstaller.canRequestPackageInstalls()`             |
/// | `requestUnknownSources`  | aucun            | `bool`      | Ouvre `ACTION_MANAGE_UNKNOWN_APP_SOURCES`, rend la main    |
/// | `getDownloadPath`        | aucun            | `String`    | Chemin absolu créé/accessible pour l'APK                  |
/// | `installApk`             | `String path`    | `bool`      | Lance l'installation via FileProvider + `ACTION_VIEW`      |
///
/// `requestUnknownSources` peut renvoyer `false` : Dart rappelle alors
/// `canInstallUnknownApps` après le retour des réglages système.
class NativeInstallService {
  NativeInstallService({MethodChannel? channel})
      : _channel = channel ?? const MethodChannel(channelName);

  static const String channelName = 'com.youssef.the_golden_beast/install';
  static const String methodCanInstall = 'canInstallUnknownApps';
  static const String methodRequestPermission = 'requestUnknownSources';
  static const String methodGetDownloadPath = 'getDownloadPath';
  static const String methodInstallApk = 'installApk';
  /// Autorité FileProvider attendue dans le manifeste du lot Android.
  static const String fileProviderAuthority =
      'com.youssef.the_golden_beast.fileprovider';

  final MethodChannel _channel;

  Future<bool> canInstallUnknownApps() async => _callBool(methodCanInstall);

  Future<bool> requestUnknownSources() async =>
      _callBool(methodRequestPermission);

  Future<String?> getDownloadPath() async {
    try {
      final value = await _channel.invokeMethod<String>(methodGetDownloadPath);
      return (value == null || value.isEmpty) ? null : value;
    } on MissingPluginException {
      throw const NativeInstallException(
        'PLUGIN_MISSING',
        'Le pont natif d’installation n’est pas encore présent dans cet APK. '
        'Utilisez l’option 2 (site officiel github.io).',
      );
    } on PlatformException catch (error) {
      throw NativeInstallException(error.code, error.message ?? 'Erreur native');
    }
  }

  /// Vérifie la permission, ouvre les réglages si besoin, puis revérifie.
  Future<bool> ensurePermission() async {
    if (await canInstallUnknownApps()) return true;
    await requestUnknownSources();
    return canInstallUnknownApps();
  }

  Future<void> installApk(String filePath) async {
    if (!await File(filePath).exists()) {
      throw const NativeInstallException(
        'APK_MISSING',
        'APK introuvable : téléchargez-le à nouveau ou utilisez '
        'l’option 2 (site officiel github.io).',
      );
    }
    try {
      final ok = await _channel.invokeMethod<bool>(
        methodInstallApk,
        <String, dynamic>{'path': filePath},
      );
      if (ok != true) {
        throw const NativeInstallException(
          'INSTALL_REFUSED',
          'Le système n’a pas accepté de lancer l’installation.',
        );
      }
    } on MissingPluginException {
      throw const NativeInstallException(
        'PLUGIN_MISSING',
        'Le pont natif d’installation n’est pas encore présent dans cet APK. '
        'Utilisez l’option 2 (site officiel github.io).',
      );
    } on PlatformException catch (error) {
      throw NativeInstallException(error.code, error.message ?? 'Erreur native');
    }
  }

  Future<bool> _callBool(String method) async {
    try {
      return await _channel.invokeMethod<bool>(method) ?? false;
    } on MissingPluginException {
      throw const NativeInstallException(
        'PLUGIN_MISSING',
        'Le pont natif d’installation n’est pas encore présent dans cet APK. '
        'Utilisez l’option 2 (site officiel github.io).',
      );
    } on PlatformException catch (error) {
      throw NativeInstallException(error.code, error.message ?? 'Erreur native');
    }
  }
}
