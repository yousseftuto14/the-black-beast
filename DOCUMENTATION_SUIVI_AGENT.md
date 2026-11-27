# DOCUMENTATION_SUIVI_AGENT.md — The Golden Beast / The Black Beast

Date de référence : **2026-11-27**
Version courante du projet : **2.2.14** (build **99**, versionCode 90)
Source de vérité : `C:\Users\youssef\Desktop\youssef clash royal api`

Ce document consigne la configuration locale Ollama/OpenCode et la procédure de
vérification à appliquer à **chaque** demande de modification. Il complète
`REGLE_EXECUTION_PERMANENTE.md`, `DOCUMENTATION_TOTALE.md` et
`MEMOIRE_CONVERSATIONS.md` (append-only). Aucun secret, token, identifiant
technique ni clé API n'est repris ici.

---

## 1. Configuration Ollama locale — contexte élargi

**Problème corrigé** : `exceeds the available context size (4096 tokens)` observé
avec `mimo-local:latest` (fenêtre de contexte chargée à 4096 tokens).

| Élément | Valeur retenue |
| --- | --- |
| Service | `http://127.0.0.1:11434` (local, écoute vérifiée) |
| Modèle de travail | `mimo-local-16k:latest` |
| Modèle parent | `mimo-local:latest` (9B, Q4_K_M, ~5,6 Go) |
| Fenêtre de contexte | `num_ctx 16384` |
| Température | `0.6` (héritée du parent, conservée) |
| Modelfile durable | `scripts/Modelfile.mimo-local-16k` |
| Autres modèles locaux | `mimo-local:latest`, `mimo-v2.6:latest` (vision) |

Contenu du Modelfile durable :

```text
FROM mimo-local:latest
PARAMETER num_ctx 16384
PARAMETER temperature 0.6
```

Reconstruction (à rejouer si le modèle est supprimé ou déplacé) :

```powershell
ollama create mimo-local-16k:latest -f scripts\Modelfile.mimo-local-16k
```

⚠️ Ne pas dépendre des fichiers `Modelfile.local` / `Modelfile.mimo16k` du
`%TEMP%` : ils sont volatile et ne survivent pas à un nettoyage du système.

### Mémoire et prudence

Observation du 2026-11-27 : RAM totale 15,8 Go, RAM libre 3,34 Go au moment de
la création. Le modèle 16k a néanmoins été **chargé et testé avec succès**
(`ollama ps` → `CONTEXT 16384`, 6,5 Go, réponse `OK`). Si la machine devient
limite (échanges disque, plantage du runner), descendre prudemment à
`PARAMETER num_ctx 8192` dans le Modelfile, reconstruire le modèle, puis
mettre à jour cette table et la note `data/agent_suivi.json` avec la valeur
retenue et la date.

---

## 2. OpenCode — référence au modèle local sans erreur 404

- OpenCode **V2** probe automatiquement `http://127.0.0.1:11434` (`/api/tags`,
  `/api/show`) et ajoute les modèles Ollama au sélecteur `/models`. Aucun
  `providers.ollama` manuel n'est nécessaire : une référence écrite à la main
  risquerait au contraire d'écraser les capacités détectées (tools / thinking).
- `~/.config/opencode/opencode.json` contient uniquement le `$schema` et le
  serveur MCP `browse` : **aucune référence à un modèle inexistant**, donc
  aucune cause de 404 côté configuration. Ne pas y ajouter de `model` global :
  le modèle Ollama reste le **second modèle**, le modèle principal inchangé.
- Sélection dans la TUI : `/models` → **Ollama** → `ollama/mimo-local-16k:latest`.
- Lancement ciblé (nécessite un vrai terminal interactif) :

```powershell
ollama launch opencode --model mimo-local-16k:latest --yes
```

---

## 3. Procédure de vérification (à chaque demande)

1. **Lire** `REGLE_EXECUTION_PERMANENTE.md`, les fins de
   `DOCUMENTATION_TOTALE.md` et `MEMOIRE_CONVERSATIONS.md`, puis vérifier la
   version dans `mobile/www/version.json`.
2. **Modifier** uniquement les fichiers ciblés. Ne jamais toucher à `.env`,
   `Liban1998$`, clés API, tokens, URL, pseudo admin ni aux comptes officiels.
3. **Vérifier localement** :

```powershell
ollama list
ollama show mimo-local-16k:latest --modelfile
ollama ps
opencode models
node --check <fichier.js modifie>
python -m py_compile <fichier.py modifie>
python -m pytest
python scripts\boot_check.py
```

4. **Synchroniser** `deploy_ready` (copie des seuls fichiers modifiés),
   `mobile/www/travail_live.json` (état en temps réel), `data/agent_suivi.json`
   (note structurée) et `MEMOIRE_CONVERSATIONS.md` (append-only).
5. **Contrôle visuel** : ouvrir/focaliser `mobile/www/travail.html` et
   `mobile/www/index.html`; vérifier console/JS, cadrage, débordements,
   responsive et surtout l'alignement des cartes et des decks (grille carrée).
   Réparer directement toute anomaly constatée.
6. **Sauvegarde unique en fin de lot**, une fois les fichiers stabilisés :

```powershell
robocopy "C:\Users\youssef\Desktop\youssef clash royal api" "C:\Users\youssef\Desktop\The Black Beast - SAUVEGARDE" /MIR
robocopy "C:\Users\youssef\Desktop\youssef clash royal api" "C:\Users\youssef\Desktop\The Black Beast - SAUVEGARDE" /L
```

7. **Compte-rendu** court en français : modifications, état de la
   synchronisation, contrôle visuel, points restants et une suggestion
   d'amélioration.

---

## 4. Fichiers de suivi

- `data/agent_suivi.json` : entrées structurées, datées, append-only.
- `deploy_ready/` : miroir de publication des fichiers concernés.
- `mobile/www/travail_live.json` : tâche courante affichée par `travail.html`.
- `MEMOIRE_CONVERSATIONS.md` : historique des interventions (jamais réécrit).

Règle rappelée : ne jamais publier en ligne sans accord explicite de Youssef.
