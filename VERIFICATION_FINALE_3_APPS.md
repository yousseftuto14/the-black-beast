# Vérification finale des 3 applications — 29 novembre 2026

Contrôle en lecture seule effectué après le déploiement de The Golden Beast 2.3.4-b115.Sources : manifeste central `00_PILOTAGE/VERSIONS_CENTRALES.json`, dépôts GitHub publics (fichiers `raw.githubusercontent.com`) et sources locales du dossier unique.

| Application | Version vérifiée | Source locale | Source distale vérifiée | Mise à jour | Dépendance serveur |
|---|---|---|---|---|---|
| The Golden Beast | 2.3.4 / build 115 (tag `v2.3.4-b115`) | `02_THE_GOLDEN_BEAST/source/mobile/www/version.json` | `raw.../the-black-beast/main/mobile/www/version.json` → 2.3.4 / 115, `maintenanceMessage` vide | GitHub Releases avec asset APK obligatoire + SHA-256 natif ; option 1 directe dans l'app, option 2 via github.io | Aucune (Render supprimé) |
| The Golden Clean (Android) | 3.18.0 / build 23 | `01_THE_GOLDEN_CLEAN/Flutter - YoussefTuto14/lib/config.dart` | `raw.../the-golden-clean-android/main/lib/config.dart` → `version = '3.18.0'`, dépôt `yousseftuto14/the-golden-clean-android` | Release `v3.18.0` avec APK + `.apk.asc` + clé publique, empreinte GPG `DE5E0B…78345` | Aucune |
| Nettoyeur PC Réel | 5.9.0 | `01_THE_GOLDEN_CLEAN/PC - YoussefTuto14/youssef_tuto14/version.py` | `raw.../nettoyeur-pc-reel/main/youssef_tuto14/version.py` → `VERSION = "5.9.0"` | Release `v5.9.0` avec `.exe` + `.asc` + clé publique, whitelist HTTPS et SHA-256 dans `updater.py` | Aucune |

## Points contrôlés

- **Beast** : `app.js` distant contient `startDirectUpdate`, `siteDownloadsUrl`, `about-update-percent` et aucun `openExternalUrl(githubReleasesUrl())` ; `MainActivity.java` distant contient `canRequestPackageInstalls` et `ACTION_MANAGE_UNKNOWN_APP_SOURCES` ; `build.gradle` versionCode 115. Release `v2.3.4-b115` avec asset `TheGoldenBeast-v2.3.4-b115.apk` (38 793 161 octets, SHA-256 `6ac06fe9581020b67edc008435ab921d078ef4041e5d9ef391116d2c1885eeae`) ; versions b107, b108, b113, b114 conservées.
- **Golden Clean Android** : APK `TheGoldenClean-Android-3.18.0.apk`, 56 103 997 octets, SHA-256 `021d446385fb6d553b953664a559c69d3462df42ea545517b043b071b960515e`, signature GPG disponible.
- **Nettoyeur PC Réel** : `TheGoldenClean-Setup-5.9.0.exe`, 66 570 437 octets, SHA-256 `caaf5b7eb8dcba81a51ccb82524f2bd5033c1a4fd41906b0055e4c282d88f520`, signature `.asc` disponible.
- **Site github.io** : accueil, `cv.html` (À propos) et `golden-beast-downloads.html` affichent 5.9.0 / 3.18.0 / 2.3.4 (build 115) avec des liens valides. Lighthouse : accessibilité 1 / bonnes pratiques 1 / SEO 1.
- **Chaîne** : `verifier-chaine.ps1` et `controle_hebdo.ps1` → `VERIFIER_CHAINE_OK` / `CONTROLE_HEBDO_OK` (pages live et asset APK en HTTP 200).

## Reste à la charge de Youssef

- Installer l'APK b115 sur un téléphone et tester les deux options de mise à jour (test Android réel).
- Fournir une clé privée GPG si une signature `.asc` est souhaitée pour l'APK Beast (aucune signature inventée).
- Faire la rotation du PAT sur GitHub si souhaité (jamais affiché ni stocké localement).
