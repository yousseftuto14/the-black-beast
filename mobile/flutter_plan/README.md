# Direction native Flutter + backend Python — The Golden Beast

> ⚠️ **Planification locale uniquement.** Ce dossier est hors de `mobile/android/app/src`, hors de
> `mobile/www` et hors de tout pipeline de build. Aucun fichier ici n'est compilé, empaqueté,
> signé ou publié. Le SDK Flutter/Dart n'est pas installé sur cette machine : aucun check Dart
> n'a été exécuté. L'APK WebView actuel reste intact et fonctionnel.

## Objectif

Remplacer progressivement le wrapper WebView par une vraie application native Flutter
(téléphone + tablette) connectée au backend Python/Flask existant. L'interface n'est plus un
DOM manipulé par `app.js` : elle est construite en widgets Material 3, avec un cache local
SQLite et une synchronisation explicite avec le serveur.

## Principes directeurs

1. **Backend inchangé** : `/api/version`, `/api/maintenance`, `/api/online/state`,
   `/api/online/message`, `/api/cr/...` restent la source de vérité. Voir
   `../android/architecture/SYNC_CONTRACT.md` pour le contrat exact (dont `maintenanceState`).
2. **Offline-first** : les cartes, les noms français et `version.json` sont embarqués ; les
   réponses API sont mises en cache dans SQLite avec `cachedAt`. Le réseau enrichit le cache,
   il ne l'efface jamais. Les écrans lisent un flux du repository, jamais un JSON brut.
3. **Une seule source de vérité** : schéma Drift/SQLite + DTO partagés. Aucune copie en dur de
   version, URL ou message de maintenance dans l'UI.
4. **Temps réel** : court terme = polling cadencé identique à `app.js` (2,5 s chat/présence,
   10 s maintenance, 60 s version) piloté par `WorkManager` et `ConnectivityManager` ; cible =
   WebSocket/SSE + FCM pour les notifications natives et la reprise instantanée au retour réseau.
5. **URL serveur** : `serverUrl` vient de `/api/version` (HTTPS), jamais de `127.0.0.1` en dur.
   Le token est stocké dans `flutter_secure_storage`, jamais dans `SharedPreferences` ni les logs.
6. **Version** : `mobile/www/version.json` reste la référence ; lors de la migration, un script
   local propagera `version`/`build` vers `pubspec.yaml`, `versionCode`/`versionName` et le
   `noticeId`. Aucune publication tant que Youssef ne l'a pas approuvée.
7. **Coexistence** : nouveaux écrans Flutter d'abord ; le WebView existant sert de repli pour
   les sections non migrées via un pont limité. On ne supprime rien tant que la parité n'est pas
   vérifiée sur telephone et tablette.

## Structure prévue

```
flutter_plan/                 ← CE dossier (templates .tmpl, non compilés)
├── README.md                 ← ce document
├── API_CONTRACT.md           ← correspondance endpoints Python ↔ clients Dart
├── pubspec.yaml.tmpl         ← dépendances à épingler le jour de l'installation du SDK
└── lib/
    ├── main.dart.tmpl
    ├── data/
    │   ├── api_client.dart.tmpl
    │   └── app_database.dart.tmpl
    ├── sync/
    │   └── sync_worker.dart.tmpl
    └── ui/
        └── adaptive_shell.dart.tmpl
```

## Chemins de migration (sans build ici)

| Étape | Travail local | Critère |
|---|---|---|
| F0 | Installer Flutter/Dart, créer le projet réel depuis ces templates, épingler les versions. | `flutter analyze` et `flutter test` verts. |
| F1 | Repository Drift + seed depuis les assets embarqués. | Tests repository en mémoire. |
| F2 | `ApiClient` + `SyncWorker` respectant `SYNC_CONTRACT.md`. | Rejoincture après `online`, cache non périmé. |
| F3 | Écrans phone (accueil, decks, messagerie). | Parité fonctionnelle avec le site local. |
| F4 | Écrans tablette (rail + panneau détail). | Rendu correct en 600 dp et 840 dp. |
| F5 | Retrait du WebView résiduel et durcissement Android. | Aucun `file:///android_asset` restant. |

## État actuel

- Plan et templates créés **uniquement en local**.
- Aucun projet Flutter réel, aucune dépendance téléchargée, aucun APK compilé/signé.
- Aucun `git push`, aucun déploiement Render, aucune modification chez les membres.
- `deploy_ready` et le site public restent inchangés.
