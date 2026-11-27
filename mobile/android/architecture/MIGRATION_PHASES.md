# Phases de migration native (sans build/publish pour l'instant)

| Phase | Objectif | Critère de fin |
|---|---|---|
| 0 — Socle | Corriger la configuration existante : URL serveur par défaut HTTPS, `allowBackup=false`, cycle de vie WebView, propagation `versionCode` depuis `version.json` (**faite** pour la version, via `build_apk.ps1 -DryRun`). | `boot_check.py` SAIN, aucun changement de version publique. |
| 1 — Données | Créer `app-data` : Room (members, messages, tournois, meta, decks), DTO + repository, seed depuis les assets embarqués. | Tests unitaires du repository avec base en mémoire. |
| 2 — Sync | Créer `app-sync` : `SyncWorker` (périodique + immédiat à la reconnexion), file d'actions, notifications natives, gestion `onAvailable`/`onLost`. | Tests du worker avec `TestListenableWorkerBuilder`. |
| 3 — UI phone | Remplacer l'écran d'accueil et la messagerie par des composables ; garder le WebView uniquement pour les écrans non migrés via `app-bridge`. | Parité fonctionnelle sur émulateur phone, 0 régression visuelle. |
| 4 — UI tablette | `WindowSizeClass` + rail de navigation + panneau détail ; ressources `values-sw600dp`. | Test sur émulateur tablette 600 dp et 840 dp. |
| 5 — Couper le pont | Retirer `AndroidBridge` et le WebView résiduel ; désactiver `usesCleartextTraffic`, retirer `REQUEST_INSTALL_PACKAGES` si update via store. | Aucune référence à `file:///android_asset` dans le code natif. |
| F0-F5 — Voie Flutter | Templates hors build dans `mobile/flutter_plan/` ; projet réel à créer seulement quand Flutter/Dart seront installés. | `flutter analyze` et `flutter test` verts avant tout remplacement du WebView. |

## Règles de chaque phase

- Modifier la source de vérité (schéma Room, DTO, repository), jamais un artefact généré.
- `npm run generate` puis `npm run check` côté site ; tests natifs `./gradlew test` côté Android.
- Ne jamais copier de secret dans le dépôt : keystore et mots de passe restent hors arbre (CI vars).
- Synchroniser `deploy_ready/mobile/android` **uniquement** quand l'utilisateur autorise la publication.
- Aucun `git push`, aucun Render, aucune signature release sans accord explicite.
