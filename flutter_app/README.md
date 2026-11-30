# The Golden Beast — application Flutter/Dart native (OPTION A)

Application locale et autonome. **Aucun backend, aucun Render, aucun jeton.**
La source de vérité est `00_PILOTAGE/VERSIONS_CENTRALES.json`, injectée à la
compilation via `--dart-define` (valeurs par défaut conformes à la version
centrale 2.3.7 / build 118 / `v2.3.7-b118`).

## Architecture

```
lib/
  main.dart                     point d'entrée (WidgetsFlutterBinding)
  app.dart                      MaterialApp + coquille à 5 onglets
  config/
    app_config.dart             constantes injectées (VERSIONS_CENTRALES.json)
    french_cards.dart           noms français officiels (clés inchangées)
    release_history.dart        historique réduit des releases installables
  models/
    version_info.dart           manifeste local / release GitHub
    update_state.dart           états d'affichage et événements de téléchargement
    card_item.dart              carte + nom français
  services/
    api_client.dart             client JSON minimal
    http.dart                   GET en flux, timeout centralisé
    version_manifest_service.dart  miroir local + GitHub Releases
    version_service.dart        comparaison de versions (logique pure)
    apk_verifier.dart           taille + SHA-256 (logique pure)
    native_install_service.dart contrat MethodChannel (pont Java à fournir)
    offline_asset_service.dart  accès hors ligne aux données embarquées
    update_service.dart         orchestration check → download → install
    update_scope.dart           injection du dépôt dans l'arbre
  theme/app_theme.dart          identité dorée
  widgets/
    golden_logo.dart            logo animé (halo pulsé + rotation)
    update_panel.dart           état + DEUX choix + progression 0→100 %
  screens/
    home_screen.dart            accueil, logo, panneau, cartes à la une
    updates_screen.dart         explication des deux options
    downloads_screen.dart       releases installables + liens github.io
    about_screen.dart           identité, cartes françaises, liens publics
    admin_screen.dart           emplacement réservé (aucun secret embarqué)
test/
  version_service_test.dart     comparaison de versions / parsing
  update_state_test.dart        états + vérification APK
  widget_test.dart              UI avec dépôt factice (sans réseau)
```

## Comportement de mise à jour

1. Le manifeste local (`VERSIONS_CENTRALES.json`) est affiché immédiatement,
   même hors ligne.
2. `GET https://api.github.com/repos/yousseftuto14/the-black-beast/releases/latest`
   est tenté ; en cas d'échec, l'état est **hors ligne**, jamais « à jour ».
3. Libellés explicites : `À jour — vX (build N)` ou
   `Nouvelle version disponible : vX (build N)`.
4. Quand une version est disponible, **deux boutons côte à côte** :
   - **1 · Installer ici** : flux HTTP réel, progression 0→100 %, vérification
     taille + SHA-256, puis installation native (permission « sources
     inconnues » gérée depuis Dart) ;
   - **2 · GitHub** : ouverture de la release officielle, avec un lien
     secondaire vers `golden-beast-downloads.html` sur github.io.
5. Un APK incomplet ou non conforme est supprimé et l'erreur est affichée.

## Contrat natif attendu (lot Android/Java — non modifié ici)

`MethodChannel('com.youssef.the_golden_beast/install')` :

| Méthode                 | Arguments     | Retour  | Attendu côté Java/Kotlin                                      |
|-------------------------|---------------|---------|---------------------------------------------------------------|
| `canInstallUnknownApps` | aucun         | `bool`  | `getPackageInstaller().canRequestPackageInstalls()`            |
| `requestUnknownSources` | aucun         | `bool`  | Ouvre `ACTION_MANAGE_UNKNOWN_APP_SOURCES`, rend la main        |
| `getDownloadPath`       | aucun         | `String`| Chemin absolu créé/accessible pour l'APK                      |
| `installApk`            | `{"path": …}` | `bool`  | `FileProvider` + `ACTION_VIEW` sur le fichier                  |

Autorité FileProvider : `com.youssef.the_golden_beast.fileprovider`.
Permissions manifeste déjà présentes : `INTERNET`, `REQUEST_INSTALL_PACKAGES`.
Côté Dart, `MissingPluginException` et `PlatformException` sont traduits en
messages clairs avec repli sur l'option 2.

## Compilation / vérification

```text
flutter pub get
flutter analyze
flutter test
flutter build apk --release   # nécessite le pont natif ci-dessus pour l'option 1
```

Surcharge possible : `GB_APP_VERSION`, `GB_APP_BUILD`, `GB_NOTICE_ID`,
`GB_RELEASE_TAG`, `GB_APK_FILE`, `GB_APK_URL`, `GB_APK_SHA256`, `GB_APK_SIZE`.
