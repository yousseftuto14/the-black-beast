# Préparation Flutter / Android Studio — The Golden Beast

Checklist **locale** pour intégrer le module membre avancé dans une application Flutter.
Rien n'est compilé ni exécuté ici : les commandes sont à lancer **à la demande**, en local.

## 1. Environnement

- `flutter doctor -v` : vérifier Flutter, Dart, Android toolchain, Android Studio et les appareils.
- Android SDK : installer une plateforme cible et les build-tools (`sdkmanager --list`), accepter les licences.
- JDK : `java -version` doit correspondre à la version attendue par le plugin Android Gradle (souvent JDK 17). Définir `JAVA_HOME`.
- Appareil : `flutter devices` — AVD émulé ou téléphone USB avec débogage actif.
- `PATH` : ajouter `flutter/bin`, `sdk/platform-tools`, `sdk/cmdline-tools/latest/bin` et le `bin` du JDK.

## 2. Structure modulaire

- Séparer `lib/core/storage` (clés `cr_member_adv_*`), `lib/features/member`, `lib/features/audio`, `lib/features/update`, `lib/features/devtools`.
- Conserver une seule source de vérité : `version.json` et le pont natif restent les références de version.
- Ne pas déplacer la logique métier existante : le module Flutter consomme les mêmes données locales.

## 3. Version et signature

- Alignement obligatoire : `versionName` = champ `version` de `version.json`, `versionCode` = champ `build`.
- Incrémenter `versionCode` à **chaque** APK interne ; ne jamais le réutiliser.
- Clé de signature : conserver le **même keystore** pour toutes les versions ; le stocker hors du dépôt et ne pas le régénérer.

## 4. Assets et permissions

- Copier `audio/golden-beast-ambient.weba` dans `assets/audio/` et déclarer le dossier dans `pubspec.yaml`.
- Audio **local uniquement** : aucun flux réseau pour la musique ni les clics.
- Permissions : limiter `INTERNET` aux contrôles locaux (`version.json`, `HEAD`) si nécessaires ; prévoir la permission d'installation de sources inconnues pour l'APK interne.

## 5. Contrôles locaux à la demande

- `flutter pub get`
- `flutter analyze`
- `flutter test`
- `flutter build apk --release`
- `flutter build appbundle`

## 6. Vérifications finales

- Aucune adresse IP affichée ni collectée.
- Tous les panneaux se ferment par bouton, clic extérieur et touche Échap.
- Textes en français, pas de débordement horizontal, mise en page existante inchangée.
- Préfixe `cr_member_adv_*` respecté pour toutes les préférences créées par le module.
