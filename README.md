# Clash Royale — AI Deck Builder & Account Analyzer

Application compagnon qui analyse un compte Clash Royale via l'API officielle
(deck actuel, niveaux, évolutions, battlelog) et génère des decks optimisés
avec explications stratégiques.

> Le « moteur IA » est un **système de règles explicites** (rôles, archétypes,
> synergies, faiblesses) : chaque recommandation est traçable et facile à
> enrichir. Aucun modèle extern coûteux n'est nécessaire.

---

## 1. Architecture

Les couches sont strictement séparées :

```
clash-royale-ai/
├── main.py                    # point d'entrée CLI
├── src/
│   ├── config.py              # variables d'environnement / .env
│   ├── api/                   # ACCÈS API (aucune logique métier)
│   │   ├── client.py          #   HTTP, Bearer, erreurs, retry, cache
│   │   ├── cache.py           #   cache JSON local avec TTL
│   │   ├── exceptions.py      #   erreurs typées
│   │   ├── sample_data.py     #   données fictives (mode hors ligne)
│   │   └── mock_client.py     #   client interchangeable pour les tests
│   ├── models/schemas.py      # normalisation des payloads API
│   ├── analysis/              # LOGIQUE MÉTIER
│   │   ├── deck_analyzer.py   #   audit du deck actuel
│   │   └── battle_analyzer.py #   analyse du battlelog
│   ├── builder/               # LOGIQUE MÉTIER
│   │   ├── knowledge_base.py  #   règles sur les cartes
│   │   └── deck_generator.py  #   génération + explications
│   ├── reporting/formatter.py # mise en forme JSON / console
│   ├── cli.py                 # INTERFACE CLI
│   └── web/app.py             # INTERFACE WEB (Flask, optionnelle)
├── tests/                     # tests unitaires (pytest)
├── .env.example               # modèle de configuration (versionné)
├── .gitignore                 # exclut .env et le cache
└── requirements.txt
```

---

## 2. Installation

```bash
# Python 3.10+ recommandé
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

python -m pip install -r requirements.txt
```

---

## 3. Configuration de la clé API

1. Créez un compte sur <https://developer.clashroyale.com>.
2. Générez une **clé API** et ajoutez votre **IP publique** à la liste des IP
   autorisées (l'API refuse toute IP non déclarée avec un HTTP 403).
3. Copiez le modèle de configuration :

   ```bash
   copy .env.example .env          # Windows
   cp .env.example .env            # macOS / Linux
   ```

4. Renseignez `.env` :

   ```ini
   CR_API_TOKEN=votre_token_ici
   CR_API_BASE_URL=https://api.clashroyale.com/v1
   CR_TIMEOUT=10
   CR_MAX_RETRIES=3
   CR_CACHE_ENABLED=true
   CR_CACHE_DIR=.cache
   CR_CACHE_TTL=3600
   ```

`.env` est **ignoré par Git** : ne le commitez jamais. Vérifiez la configuration :

```bash
python main.py config
```

### Mode hors ligne

Aucun token ? Ajoutez `--offline` : l'application utilise un jeu de données
fictif réaliste qui reproduit le format de l'API.

```bash
python main.py --offline config
python main.py --offline cards
```

---

## 4. Lancement rapide sur Windows

Double-cliquez sur **`LANCER.bat`** : un menu permet d'analyser un compte,
générer des decks, ouvrir l'interface web, régénérer les rapports, lancer
les tests ou vider le cache — sans taper de commande.

Les rapports de démonstration sont déjà générés dans `sorties/` :
`rapport_analyse.txt`, `diagnostic.json`, `decks_proposes.txt`, `decks.json`.
Pour les régénérer : `python generer_rapports.py`.

**Application Windows :** double-clique sur `LANCER_WINDOWS.bat` (interface
Tkinter au style Clash Royale) ou lance directement
`dist\ClashIntelligence.exe` (17 Mo, autonome). Pour régénérer l'exécutable
après une modification : `desktop\build_exe.bat`.

---

## 5. Utilisation (CLI)

### Analyser un compte

```bash
python main.py --offline analyze "#QGRJ0CY"
python main.py analyze "#QGRJ0CY" --json > diagnostic.json
```

L'audit retourne : coût moyen et courbe d'élixir, rôles (win condition, sorts,
anti-air, bâtiments), cartes sous-évoluées, synergies, score/grade, et analyse
du battlelog (winrate, couronnes, séries, matchups problématiques).

### Générer des decks

```bash
# 3 decks basés sur les cartes possédées
python main.py --offline decks "#QGRJ0CY"

# Forcer Hog Rider, exclure Sparky, viser le cycle
python main.py --offline decks "#QGRJ0CY" --lock hog_rider --exclude sparky --strategy cycle --count 3

# Sortie JSON pour un autre outil
python main.py --offline decks "#QGRJ0CY" --lock hog_rider --json
```

Les noms de cartes sont acceptés en clé `snake_case` (`hog_rider`) ou en nom
complet (`"Hog Rider"`). Chaque deck proposé contient 8 cartes possédées,
au moins une win condition, des sorts et une couverture anti-air, et est
accompagné d'un plan de jeu, de synergies et de faiblesses.

### Gérer le cache

```bash
python main.py cache
python main.py cache --clear
```

---

## 6. Application mobile (APK)

L'application Android est un projet WebView autonome dont l'interface se
trouve dans `mobile/www/` (HTML/CSS/JS) et le wrapper natif dans
`mobile/android/`. Elle inclut : splash animé avec la calligraphie
**The Black Beast**, audit du compte, générateur de decks, espace
communauté (membres connectés + messages texte/photos/vidéos/notes vocales),
mode maintenance et écran « À propos » avec les réseaux du créateur.

- Aperçu sur PC : `python server_communaute.py` puis http://127.0.0.1:5001/mobile/
- APK généré : `mobile/android/app/build/outputs/apk/release/app-release.apk`
- Régénérer les données intégrées après modification : `python scripts/export_mobile_data.py`
- Procédure complète de mise à jour / maintenance : `PLAN_DE_TRAVAIL.md`

Le token API et l'URL du serveur communauté se saisissent dans l'application
(écran « À propos → Paramètres ») et sont conservés sur l'appareil. Pour le
mode en ligne, l'IP utilisée par le téléphone doit être autorisée sur la clé
API (sinon rester en mode démo).

---

## 7. Interface web (optionnelle)

```bash
python -m flask --app src.web.app run
# ou
python src/web/app.py
```

Ouvrez <http://127.0.0.1:5000>. Le formulaire permet d'analyser un compte et
de générer des decks (cases « mode hors ligne » incluse). Deux endpoints JSON
sont également disponibles :

- `POST /api/analyze` — corps `{"tag": "#QGRJ0CY", "offline": false}`
- `POST /api/decks` — corps `{"tag": "#QGRJ0CY", "lock": ["hog_rider"],
  "exclude": [], "count": 3, "strategy": "cycle", "offline": false}`

---

## 8. Tests

```bash
python -m pytest -q
```

Les tests couvrent le cache, la normalisation des modèles, la gestion des
erreurs HTTP, les deux analyseurs, le générateur (contraintes de verrouillage
et d'exclusion) et le CLI en mode hors ligne.

---

## 9. Cas limites pris en charge

| Situation | Comportement |
|---|---|
| Tag mal formé | `InvalidTagError` (validation `^#[0-9A-Z]{3,12}$`) |
| Joueur introuvable (404) | `PlayerNotFoundError` avec message clair |
| Token invalide (401) | `AuthenticationError` |
| IP non autorisée (403) | `ForbiddenIPError` (indique le portail développeur) |
| Limite de requêtes (429) | retry avec `Retry-After`, puis `RateLimitError` |
| Erreur serveur (5xx) / réseau | retry exponentiel puis `APIError` / `NetworkError` |
| Historique vide | diagnostic « aucun combat » au lieu d'une erreur |
| Cache corrompu | ignoré silencieusement, requête réseau effectuée |
| Carte verrouillée non possédée | avertissement dans le deck généré |
| Trop peu de cartes possédées | `ValueError` explicite |

---

## 10. Limites et pistes d'amélioration

- L'API renvoie désormais `/v1/cards` sous la forme `{"items": [...]}` avec un
  champ `elixirCost`. Le client gère automatiquement les deux formats et les
  coûts officiels remplacent ceux de la base de règles quand ils sont
  disponibles. La base locale (`knowledge_base.py`) sert de repli et apporte
  les rôles/synergies.
- Les analyses sont heuristiques et ne remplacent pas un entraînement sur de
  grandes quantités de matchs. La structure permet d'ajouter un modèle ML
  derrière `analysis/` sans toucher à l'API ni aux interfaces.
- Respectez le rate-limiting de l'API et ne partagez jamais votre token.
