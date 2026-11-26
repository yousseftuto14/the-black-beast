# Conformité avec SPEC1.md (AGENTS.md)

Projet recalculé à partir de `SPEC1.md`, **sans changer le design actuel**
(thème bleu ciel, calligraphie The Black Beast, couronne SVG, icônes officielles).

| Spec | Exigence | Implémentation | État |
|---|---|---|---|
| §1 | Analyse profil + niveaux + évolutions + deck + battlelog, génération IA/règles | `src/analysis/`, `src/builder/` | ✅ |
| §2 | Connexion API : tag `#QGRJ0CY`, `%23`, Bearer, IP autorisée, rate-limiting | `src/api/client.py` (encodage, 401/403/404/429, retry `Retry-After`) | ✅ |
| §2 | Coût moyen en élixir | `DeckReport.avg_elixir` | ✅ |
| §2 | Équilibre attaque / défense / anti-air / sorts / win condition / cycle | `DeckReport.attack`, `defense`, `balance`, `anti_air`, `spells`, `win_conditions`, `cycle`, `cost_curve` | ✅ |
| §2 | Cartes sous-évoluées / mal adaptées | `DeckReport.underleveled` (plafond = niveau roi + 1, max 16) | ✅ |
| §2 | Battlelog (25 derniers matchs), patterns, matchups, régularité | `BattleReport` : winrate, couronnes, séries, forme, matchups problématiques (API 2026 renvoie 30 combats, tous analysés) | ✅ |
| §2 | Générateur : decks cohérents basés sur cartes/niveaux possédés | `DeckGenerator` (pool = collection, score = niveau + synergies) | ✅ |
| §2 | Verrouiller / exclure des cartes | `--lock` / `--exclude` (CLI), sélecteur visuel (web/APK/Windows), variantes Évolution/Héros | ✅ |
| §2 | Plan de jeu, synergies, faiblesses | `DeckSuggestion.plan`, `synergies`, `weaknesses` | ✅ |
| §3.1 | Client API : erreurs HTTP, cache local, `.env` jamais commité | `src/api/`, `.env`, `.env.example`, `.gitignore` | ✅ |
| §3.2 | Diagnostic structuré JSON + affichage clair | `reporting/formatter.py`, `--json`, écrans Analyse | ✅ |
| §3.3 | Recommandation avec verrouillage + IA explicable | `builder/knowledge_base.py` (125 règles) | ✅ |
| §3.4 | Interface CLI et/ou web/mobile | CLI, web Flask, APK Android, EXE Windows | ✅ |
| §3.5 | README installation / clé API / exécution | `README.md`, `INSTALLER_APK.md`, `PARAMETRES.md`, `ADMIN_GUIDE.md` | ✅ |
| §4 | `/v1/cards`, `/players/{tag}`, `/battlelog` | Tous utilisés, avec adaptation au format 2026 (`items`, `cards`, résultat déduit des couronnes) | ✅ |
| §5 | Séparation API / métier / interface | dossiers `api/`, `analysis/`, `builder/`, `reporting/`, `cli.py`, `web/` | ✅ |
| §5 | Secrets protégés, `.env.example` | ✅ (token réel uniquement dans `.env`, ignoré par Git) | ✅ |
| §5 | Cas limites : tag invalide, 401, 403, 404, 429, historique vide | exceptions typées + messages clairs + tests | ✅ |
| §5 | Étapes incrémentales et tests | 38 tests pytest, 3 apps compilées | ✅ |

## Vérification rapide

```bash
python -m pytest                       # 38 tests
python main.py analyze "#QGRJ0CY"      # diagnostic JSON/console du vrai compte
python main.py decks "#QGRJ0CY" --lock fût_à_gobelins --count 3
```
