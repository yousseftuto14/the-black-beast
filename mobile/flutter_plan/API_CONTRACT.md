# Contrat API — client Flutter ↔ backend Python

Ce document résume les points d'entrée que le futur client Flutter doit consommer. Le contrat
détaillé (sources de vérité, gardes anti-chevauchement, reconnexion, hors ligne) est dans
`../android/architecture/SYNC_CONTRACT.md`.

| Besoin | Route Python | Champ clé | Règle client |
|---|---|---|---|
| Version / build / URL | `GET /api/version` | `version`, `build`, `noticeId`, `serverUrl`, `maintenanceState` | Lire une seule fois au boot, puis toutes les 60 s et au retour `online`. |
| Maintenance | `GET /api/maintenance` | objet complet + `eta_seconds` | Appliquer `maintenanceState` tel quel ; ne jamais réappliquer un ancien payload. |
| État live | `GET /api/online/state` | `members`, `messages`, `serverTime`, `maintenanceState`, `maintenance` | `maintenanceState` prime ; le booléen sert de signal de repli. |
| Santé / drift | `GET /health` | `version`, `build`, `noticeId`, `maintenance`, `dbOk` | Utile au diagnostic, pas à l'UI. |
| Présence | `POST /api/online/ping`, `/api/online/leave` | — | Appeler au retour réseau et à la fermeture, pas seulement au polling. |
| Messages | `POST /api/online/message` | `type`, `text`/`data` | File d'attente locale si hors ligne, réémission au retour réseau. |
| Données Clash Royale | `GET /api/cr/<path>` | — | Passer par le proxy Flask : le token ne doit jamais être envoyé depuis le client à l'API publique. |

## Règles de cache

- `Cache-Control: no-store` est posé par le backend sur `/api/*`, `/health` et `/mobile/version.json`.
- Le client met en cache les réponses dans SQLite avec `cachedAt`, **jamais** dans un service worker.
- `maintenanceState` et `version` ne sont jamais servis depuis le cache quand le réseau répond.
- Les cartes/icônes restent en cache-first (économie de forfait mobile).

## Sécurité

- Base URL HTTPS lue depuis `serverUrl` ; aucun `127.0.0.1` en dur dans le build Flutter.
- Token dans `flutter_secure_storage`.
- Aucun secret (`Liban1998$`, `.env`, clés, token Render) dans le dépôt ni dans les logs.
