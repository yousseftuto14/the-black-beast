# Contrat de synchronisation — maintenance, version, état live

> Document de **structuration locale uniquement**. Aucun build, aucun push, aucun déploiement.
> Ce contrat décrit le comportement attendu côté client (web et future app native) et sert de
> source de vérité pour `SyncWorker` / `CommunityRepository` (voir `README.md`).

## 1. Sources de vérité

| Donnée | Source autoritative | Usage | Ne pas utiliser comme source |
|---|---|---|---|
| Maintenance complète | `GET /api/maintenance` | Bandeau, verrouillage total, message, ETA | Booléen seul, cache local |
| Maintenance (signal + snapshot) | `GET /api/online/state` → `maintenanceState` (objet complet) et `maintenance` (booléen de repli) | Appliquer le bandeau sans requête supplémentaire ; le booléen sert de signal de repli | Affichage du booléen seul |
| Version / build / notice | `GET /api/version` | Badge, notes, alerte de mise à jour, URL serveur | `mobile/www/version.json` (fallback local seulement) |
| Présence / messages | `GET /api/online/state` | Chat et membres en direct | `localStorage.cr_cached_state` (cache hors ligne seulement) |
| Configuration locale | `version.json` + `AndroidBridge.getConfig()` | Valeurs de départ au boot | Remplacer la réponse serveur |

`mobile/www/version.json` contient `maintenance: false` : c'est un instantané embarqué, pas un état
serveur. Le manifeste `/api/version` écrase ce champ avec l'état réel au démarrage.

## 2. Réponses attendues

`GET /api/maintenance` :

```json
{
  "maintenance": true,
  "full": false,
  "message": "THE GOLDEN BEAST est en maintenance",
  "started_at": 0,
  "estimate_minutes": 15,
  "tasks": [{"label": "...", "minutes": 15, "at": "12:30"}],
  "updated_at": 0,
  "eta_seconds": 842
}
```

`GET /api/version` (champs utilisés par le client) :

```json
{
  "version": "2.2.14",
  "build": 99,
  "noticeId": "2026-11-27-v2.2.14-b99",
  "serverUrl": "https://the-black-beast.onrender.com",
  "maintenance": false,
  "releaseNotes": ["..."],
  "updateHistory": [{"version": "2.2.14", "date": "...", "notes": ["..."]}],
  "developerNotes": {"title": "...", "notes": ["..."]}
}
```

`GET /api/online/state` renvoie `members`, `messages`, `you`, `serverTime`, `deletedIds`, `purgeAt`,
`maintenanceState` (objet identique à `/api/maintenance`) et `maintenance` (booléen de compatibilité).
Le booléen seul est un **signal** ; la payload complète est appliquée directement quand elle est présente.

## 3. Règles client (web actuel, cible native)

1. **Boot** : charger la config locale, appliquer l'état local comme placeholder, puis interroger
   `/api/maintenance` et `/api/version` avant d'afficher l'UI définitive.
2. **Périodicité** : maintenance toutes les 10 s, version toutes les 60 s, présence/chat toutes les
   2,5 s uniquement lorsque l'écran concerné est actif. Les gardes anti-chevauchement interdisent
   deux requêtes simultanées du même type.
3. **Reconnexion** : `online`, `focus` et `visibilitychange` déclenchent une resynchronisation
   immédiate (version + maintenance + poll), sans doubler une requête déjà en vol.
4. **Maintenance** : ne jamais réappliquer un ancien payload. Utiliser `maintenanceState` fourni par
   `/api/online/state` ; à défaut, si le booléen diverge, appeler `/api/maintenance`. Le verrouillage
   total s'applique seulement si `maintenance && full && !owner`, et la navigation forcée vers le chat
   ne se déclenche qu'au moment du passage en état verrouillé (idempotent).
5. **Version** : une modification est détectée quand `version` **ou** `noticeId` diffère de la
   dernière valeur vue. Le premier boot initialise ces valeurs (aucune fausse alerte permanente).
   `showUpdateNotice`, le CTA et le rechargement automatique passent par une seule fonction.
6. **Hors ligne** : conserver le dernier état connu et le cache `cr_cached_state` (60 derniers
   messages + membres + maintenance + version + horodatage). Ne jamais inventer une maintenance
   active ni une nouvelle version hors ligne. Au retour du réseau, l'état serveur reprend la main.
7. **Identité / secrets** : aucune URL `127.0.0.1` en dur dans la cible native, aucun token dans les
   assets, `usesCleartextTraffic` reste `false` ; l'URL vient du manifeste distant puis du Keystore.

## 4. Correspondance avec l'architecture native cible

- `CommunityRepository` expose `observeMaintenance()`, `observeVersion()`, `observeLiveState()`.
- `SyncWorker` (WorkManager + `ConnectivityManager`) applique les règles 2 à 6 et persiste les
  réponses dans Room ; les écrans Compose observent un `Flow`, jamais le JSON brut.
- `LegacyBridgeAdapter` expose les mêmes payloads à l'ancien WebView pendant la migration, pour
  que `app.js` et le futur code natif ne divergent pas.
- Le cache Room remplace `localStorage.cr_cached_state` ; les assets cartes/icônes restent embarqués.

## 5. État local

Ces règles sont déjà appliquées dans `mobile/www/js/app.js` (fonctions `checkVersion()`,
`checkMaintenance()`, `scheduleMaintenanceSync()`, gardes de polling et resync réseau). La partie
native reste un plan hors Gradle : aucun fichier de ce dossier n'est compilé ou publié.
