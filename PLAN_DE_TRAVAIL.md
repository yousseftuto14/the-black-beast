# PLAN DE TRAVAIL — Clash Intelligence by The Black Beast

> Application compagnon Clash Royale : analyse de compte, générateur de decks,
> communauté en ligne, messagerie avec photos / vidéos / notes vocales.
> Version actuelle : **1.0.0** (build 1).

---

## 🎯 Vision

Une application mobile premium qui ressemble à l'univers Clash Royale (or,
pourpre, diagonales, couronne) mais avec une identité propre :

**The Black Beast** — calligraphie dorée en en-tête, splash animé,
signature dans l'écran « À propos » avec les réseaux sociaux.

---

## ✅ Version 1.0.0 — LIVRÉE

| Module | État | Fichiers |
|---|---|---|
| Client API officiel + cache + erreurs | ✅ | `src/api/` |
| Normalisation des données (format 2026) | ✅ | `src/models/schemas.py` |
| Audit du deck + battlelog | ✅ | `src/analysis/` |
| Générateur de decks (lock/exclude/stratégie) | ✅ | `src/builder/` |
| Interface web desktop | ✅ | `src/web/app.py` |
| Application Windows (EXE) | ✅ | `desktop/clash_intelligence.py`, `dist/ClashIntelligence.exe` |
| CLI + lanceur Windows | ✅ | `main.py`, `LANCER.bat` |
| App mobile (interface premium) | ✅ | `mobile/www/` |
| Moteur JavaScript embarqué | ✅ | `mobile/www/js/engine.js` |
| Projet Android WebView + pont natif | ✅ | `mobile/android/` |
| Serveur communauté (présence/chat/médias) | ✅ | `src/online/online_app.py` |
| Mode maintenance + manifeste de version | ✅ | `mobile/www/version.json`, `/api/maintenance` |
| Identité visuelle + calligraphie + réseaux | ✅ | `mobile/www/css/app.css`, écran « À propos » |
| Tests automatisés (37) | ✅ | `tests/` |

### Fonctions de la v1 dans l'APK
- Splash animé avec couronne et signature calligraphiée.
- Navigation basse : Accueil / Analyse / Decks / En ligne / À propos.
- **Accueil** : trophées, winrate, collection, top 3 des matchups.
- **Analyse** : score / grade, composition, forces, faiblesses, recommandations IA,
  battlelog. Mode démo (intégré) ou mode en ligne (API officielle via le pont natif).
- **Decks** : 3 decks générés avec cartes, plan de jeu, synergies et faiblesses.
- **En ligne** : membres connectés, messagerie texte, **photos**, **vidéos**,
  **notes vocales** (Micro + MediaRecorder).
- **À propos** : biographie, sources/bibliographie, WhatsApp, TikTok, YouTube,
  paramètres (serveur communauté + token API).

---

## 🔧 Formulaire de mise à jour (comme Clash Royale)

Le mode maintenance est **piloté par le serveur** : l'application le lit au
démarrage (`mobile/www/version.json` ou `/api/version` via le pont natif).
Quand il est actif, l'APK affiche l'écran « Maintenance en cours » avec le
numéro de version, exactement comme un serveur de jeu en pause.

### Procédure à chaque modification
1. Modifier le code (Python et/ou `mobile/www/`).
2. Incrémenter `version` + `build` dans `mobile/www/version.json`
   et `versionName` / `versionCode` dans `mobile/android/app/build.gradle`.
3. Activer la maintenance :
   ```bash
   python -c "import requests; requests.post('http://127.0.0.1:5001/api/maintenance', json={'maintenance': True, 'message': 'Mise à jour en cours'})"
   ```
4. Régénérer les données de l'app :
   ```bash
   python scripts/export_mobile_data.py
   ```
5. Recompiler l'APK (voir `README.md`, section Android).
6. Mettre à jour l'APK sur le serveur de distribution.
7. Désactiver la maintenance :
   ```bash
   python -c "import requests; requests.post('http://127.0.0.1:5001/api/maintenance', json={'maintenance': False})"
   ```

---

## 📝 Demandes en attente (à faire plus tard, pas dans la v1.1.0)

Demandées par Youssef, **à ne pas implémenter pour l'instant** :

1. **Images des cartes dans l'analyse** : dans l'écran « Analyse », afficher les
   vraies miniatures des cartes du deck (comme dans le générateur), et pas
   seulement les noms en texte.
2. **Noms de cartes en français, comme dans le jeu** : remplacer les noms
   anglais de l'API par les équivalents français, par exemple :
   - Hog Rider → **Cochon**
   - Dark Prince → **Prince Ténèbre**
   - Electro Wizard → **Électromagicien** (pas « Electro Wizard »)
   - et ainsi pour toutes les cartes.

Ces améliorations sont prévues pour la **v1.2**.

---

## 🚀 Feuille de route

### v1.1 — Finitions visuelles
- Animations de transition entre écrans, cartes en 3D, sons de interface.
- Avatar personnalisé (couronne / bannières) et thèmes (Or / Pourpre / Noir).
- Miniatures de cartes officielles chargées depuis les `iconUrls` de l'API.

### v1.2 — Communauté avancée
- Réactions aux messages, statuts « en ligne », notifications push.
- Salons (général, decks, entraînement), modération.
- Compression vidéo côté client et limite de durée.

### v2.0 — Intelligence améliorée
- Scoring de méta à partir des battlelogs de la communauté.
- Historique des decks recommandés et taux de victoire suivi.
- Comparateur de decks (force / faiblesse / matchups).

### v2.1 — Multijoueur & comptes
- Comptes utilisateurs, amis, classement entre amis.
- Partage de decks en un clic dans le chat.

### v3.0 — Plateforme
- Hébergement cloud, base de données PostgreSQL, stockage médias objet.
- Tableau de bord admin (maintenance, versions, statistiques).
- Distribution Play Store.

---

## 🌐 Mise en ligne (pour que les amis se connectent)

1. Lance le serveur communauté :
   ```bash
   python server_communaute.py     # écoute sur 0.0.0.0:5001
   ```
2. Pour un test sur le même Wi-Fi : dans l'APK, « À propos → Paramètres →
   Serveur communauté », remplace `127.0.0.1` par l'IP locale du PC
   (ex. `http://192.168.1.20:5001`).
3. Pour Internet : déploie `src/online/online_app.py` sur un hébergeur Python
   (Render, Railway, VPS…) et indique l'URL publique dans l'application.
4. Le token API est lié à une **IP autorisée** : si le téléphone utilise une
   autre IP que le PC, ajoute-la à la clé sur developer.clashroyale.com,
   ou laisse le mode démo activé.

---

## 📞 Identité & réseaux

- **Créateur** : The Black Beast
- **WhatsApp** : +961 71 291 856 → https://wa.me/96171291856
- **TikTok** : @youuseftuto14 → https://www.tiktok.com/@youuseftuto14
- **YouTube** : @yousefnetcom → https://www.youtube.com/@yousefnetcom

> Si un lien ne correspond pas exactement à ton profil, envoie-moi le lien
> complet et je le corrige dans `mobile/www/index.html`.

---

## 📦 Livrable final

- Application Windows : `dist/ClashIntelligence.exe` (17 Mo, autonome)
- APK installable : `ClashIntelligence-v1.0.0.apk`
- Code source versionné, scripts de régénération des données,
  procédure de maintenance et feuille de route pour les versions suivantes.
