# Architecture native — The Golden Beast (phase suivante)

> ⚠️ Dossier de **structuration / planification uniquement**. Les fichiers de ce dossier sont
> volontairement **hors des source sets Gradle** (`app/src/main`). Ils ne sont donc **ni compilés,
> ni empaquetés, ni publiés** dans l'APK actuel. Aucun build, aucun push, aucun déploiement n'a été
> effectué lors de cette étape.

## État actuel (constat)

- `app/src/main/java/com/youssef/clashintel/MainActivity.java` : une seule `Activity` avec
  `new WebView(this); setContentView(web)` et `file:///android_asset/index.html`.
- Le pont `AndroidBridge.call()` fournit already notifications, réglages, mise à jour APK et
  quelques appels API, mais **toute l'UI et tout le sync sont en JavaScript**.
- Aucun `Service`, `WorkManager`, `Room`, WebSocket/FCM, aucun layout XML ni ressource `-sw600dp`.
- Les assets `mobile/www` sont copiés tels quels dans `assets/` ; les URLs absolues `/mobile/...`
  du PWA ne fonctionnent pas sous `file://`.
- `getConfig()` renvoie par défaut `http://127.0.0.1:5001`, ce qui écrase l'URL HTTPS du manifest
  et est bloqué par `usesCleartextTraffic="false"` : le sync communautaire ne démarre pas tout seul.
- `versionCode` synchronisé sur `build` : `scripts/build_apk.ps1` propage désormais `build` de `version.json` dans `app/build.gradle` avant Gradle (dérive 90/99 corrigée, aucun APK compilé).

## Cible : application native offline-first (téléphone + tablette)

```
architecture/
├── README.md                     ← ce document
├── SYNC_CONTRACT.md              ← contrat maintenance / version / état live
├── LOCAL_AUDIO.md                ← musique embarquée dans assets/, zéro 4G répétée
├── ../flutter_plan/              ← direction Flutter native (templates, hors build)
├── MIGRATION_PHASES.md           ← découpage du travail, sans compilation
├── app-core/                     ← conteneur DI, config, résultat d'erreur
├── app-data/                     ← Room (cache local) + sources distantes (API Flask)
├── app-sync/                     ← WorkManager, connectivité, notifications
├── app-ui/                       ← Compose adaptatif (phone / tablette)
├── app-bridge/                   ←adaptateur de compatibilité pour l'ancien AndroidBridge
```

### Principes

1. **Une seule source de vérité** : le schéma Room et les DTO partagés. Les écrans ne lisent
   jamais directement le JSON réseau ni le DOM ; ils observent un `Flow` du repository.
2. **Offline-first** : assets locaux (cartes, icônes, snapshot `data.js`) + base Room amortie.
   Le réseau enrichit le cache, il ne le remplace pas.
3. **Sync temps réel** :
   - contrat détaillé dans `SYNC_CONTRACT.md` (sources de vérité, gardes, reconnexion, hors ligne) ;
   - court terme : `SyncWorker` périodique + `ConnectivityManager` + polling 2,5 s uniquement
     quand l'écran concerné est actif (contrat repris de `app.js`) ;
   - cible : FCM (ou WebSocket/SSE côté serveur) pour réveiller l'app et pousser les messages,
     avec notifications natives même quand l'activité est en arrière-plan.
4. **UI native** : Jetpack Compose + `WindowSizeClass`. Téléphone = navigation basse, une colonne ;
   tablette = rail de navigation + panneau secondaire (deck / détail) ; aucun WebView dans les
   nouveaux écrans.
5. **Sécurité** : URL serveur depuis configuration distante signée (jamais `127.0.0.1` en dur),
   token dans Android Keystore, `allowBackup="false"`, bridge limité à une liste d'origines,
   cycle de vie WebView géré (`onPause`/`onResume`) tant que le bridge existe.
6. **Version** : `scripts/build_apk.ps1` propage `build` de `mobile/www/version.json` dans
   `app/build.gradle` (`versionCode`) avant tout Gradle. Le mode `-DryRun` vérifie cette propagation
   sans télécharger d'outil, compiler ou signer quoi que ce soit.
7. **Direction Flutter** : `mobile/flutter_plan/` documente la cible Flutter + backend Python
   (offline-first, WorkManager, Material adaptatif). Le SDK Flutter n'est pas installé : ces
   templates `.tmpl` ne sont pas compilés et l'APK WebView actuel reste inchangé.

## Pourquoi ce dossier ne casse rien

- Gradle ne voit pas `architecture/` : aucun plugin Kotlin, aucune dépendance Compose/Room/WorkManager
  n'a été ajoutée au build existant.
- L'APK actuel reste le WebView existant, fonctionnel et inchangé.
- La migration se fera module par module (voir `MIGRATION_PHASES.md`), avec tests natifs à chaque étape.
