# DOCUMENTATION_SUIVI_AGENT.md — The Golden Beast / The Black Beast

Date de référence : **2026-11-27**
Version courante du projet : **2.2.14** (build **99**, versionCode **99**, synchronisé depuis `version.json`)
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

---

## 5. Version native (Android)

- Source de vérité : `mobile/www/version.json` (`version`, `build`).
- `scripts/build_apk.ps1` copie `build` dans `versionCode` de
  `mobile/android/app/build.gradle` avant tout Gradle, avec écriture sans BOM.
- Vérification sans effet de build :

```powershell
powershell -ExecutionPolicy Bypass -File scripts\build_apk.ps1 -DryRun
```

- Le contrôle « build strictement supérieur au précédent » reste actif pour une
  vraie compilation ; il n'est ignoré que dans ce `-DryRun`.
- État courant : `versionCode 99` = `build 99`. Aucun APK n'a été compilé ni
  signé ; `deploy_ready` reste non synchronisé tant que la publication n'est pas
  approuvée.

---

## 6. Maintenance et synchronisation d'état

- Source de vérité : `data/maintenance.json`. Les endpoints `/api/maintenance`,
  `/api/version` et `/api/online/state` exposent la même payload complète
  (`maintenanceState`) ; le booléen `maintenance` est conservé pour compatibilité.
- Les routes `/api/*`, `/health` et `/mobile/version.json` répondent avec
  `Cache-Control: no-store`. Le service worker ne met pas en cache `/api/` ni
  `/health`.
- Côté client, une seule fonction de vérification de version et une seule
  vérification de maintenance, avec garde anti-chevauchement. Resynchronisation
  sur `focus`, `visibilitychange` et `online`. Le verrouillage plein écran ne
  redéclenche pas la navigation vers le chat à chaque poll.
- Vérification locale rapide :

```powershell
npm run check
npm run verify
```

- Le contrat complet est décrit dans
  `mobile/android/architecture/SYNC_CONTRACT.md`. Aucun APK n'est compilé/signé,
  aucun push ni déploiement n'est effectué en mode local.

---

## 7. Visuel local et direction Flutter

- Le deck constructeur est placé avant le catalogue dans `mobile/www/index.html` :
  il reste épinglé pendant le défilement des cartes. Décalage `128px` sans
  maintenance, `184px` avec le bandeau ; hauteur 240 px dans les deux dispositions.
- Audit local des sept écrans et de `travail.html` : aucune erreur console, aucun
  débordement horizontal. Le positionnement du curseur passe par
  `System.Windows.Forms.Cursor` ; `pyautogui`, `pynput` et `uiautomation` ne sont
  pas installés. Les clics visibles sont faits dans le navigateur intégré.
- `mobile/flutter_plan/` contient le plan et les templates non compilés de la
  cible Flutter + backend Python (Drift/SQLite, ApiClient, SyncWorker, UI
  adaptative). Flutter/Dart sont absents de la machine : aucun check Dart.
- Vérification locale après modification visuelle : `npm run check`,
  `npm run verify`, puis rafraîchir `http://127.0.0.1:5001/mobile/` et
  `http://127.0.0.1:5001/mobile/travail.html` dans le navigateur intégré.
- Aucun changement chez les membres tant que Youssef n'a pas approuvé la
  publication : pas de push, pas de Render, pas d'APK final, pas de `deploy_ready`.


## 8. Commande de vérification automatique corrigée

- `.opencode/.completion-check-command` et le kit source `$Sync\completion-check-command` contiennent désormais uniquement `npm run check`, sans fences ```` ```bash ```` / ```` ``` ````. Cela supprime l'erreur PowerShell `"'```bash' n'est pas reconnu..."`.
- La correction a été faite dans la source de vérité (kit OneDrive) puis copiée dans le projet ; les hashes SHA-256 sont identiques.
- `npm run check` repasse intégralement au vert : 63 tests, `RESULTAT: SAIN`, versions locale/Render 2.2.14/build 99 et noticeId identiques.
- Toujours strictement local : aucun push, aucun Render, aucun APK final, aucun changement chez les membres.

- Précision : le plugin met la commande en cache au démarrage de la session. La correction du fichier ne suffit pas à la session en cours ; elle a été ré-enregistrée via l'API de commande de session avec le bloc `bash` corrigé.


## 9. Refonte locale des panneaux, du deck et de la presence (regles 112-116)

- Regles 112 a 116 ajoutees dans `DOCUMENTATION_TOTALE.md` : execution complete des instructions, zero regression transversale, ouverture/fermeture garantie de toute surface UI, etat interconnecte et non destructif, visibilite locale en direct.
- `mobile/www/index.html` : panneau de mise a jour fermable (`#up-close`), lien APK copiable (`#up-copy`), strap de travail du deck en deux colonnes sur grand ecran, `member.html` signale comme simple demo locale, Cinzel charge et zoom mobile autorise.
- `mobile/www/css/app.css` : grille `.deck-workspace`, cartes de selection plus grandes, pastille `+N` dans la bande de presence.
- `mobile/www/js/app.js` : fermeture propre de `#update-panel`, `#swap-modal`, `#chat-admin-menu` et raccourci Escape unique ; archive d'un message par `api()` au lieu de `post()` indefini ; presence avec compte pluriel, masquages respectes et fallback ; maintenance basculee depuis `maintPayload` sans rechargement ; bouton de mise a jour ouvre le panneau au lieu d'un clic mort ; chaines vocales corrigees.
- Flutter/Dart absents de la machine : seul le plan local `mobile/flutter_plan/` existe, aucun build ni check Dart.
- Verification : `node --check`, `py_compile`, `npm run check` (63 tests, postcheck RESULTAT: SAIN, 115 regles MD uniques) et `npm run verify` au vert.
- Strictement local : aucun push, aucun Render, aucun APK compile/signe, aucune publication, `deploy_ready` non resynchronise.

- Correction finale : .deck-workspace utilise lign-items: stretch pour que la colonne du deck garde la hauteur du sélecteur et que le collage à 184 px fonctionne sous le bandeau (vérifié en largeur desktop simulée).


## 10. Flux developpeur lateral et curseur visible (regles 117-119)

- Regles 117 a 119 ajoutees dans `DOCUMENTATION_TOTALE.md` apres la regle 116.
- `mobile/www/travail_live.json` utilise les cles lues par `travail.html` (`tache`, `detail`, `statut`) et liste six etapes de travail.
- `mobile/www/index.html` et `mobile/www/css/app.css` : panneau `#dev-feed` a droite, backdrop, bouton de fermeture et style dedie.
- `mobile/www/js/app.js` : sonde locale toutes les 5 secondes pour les sessions developpeur, ouverture automatique pendant `en_cours_local` sauf fermeture explicite, fermeture par bouton, backdrop ou Escape, et fermeture automatique a la sortie du mode developpeur.
- Curseur visible : `C:\Users\youssef\AppData\Local\Temp\oc_live_cursor.ps1` utilise `System.Windows.Forms.Cursor` et a ete affiche pendant la verification. `pyautogui`, `pynput` et `uiautomation` ne sont pas installes.
- Verification : `node --check`, `py_compile`, `npm run check` et `npm run verify` locaux. Aucun push, Render, APK ou publication.


## 11. Bascule directe du flux developpeur (regle 120)

- Regle 120 ajoutee apres la regle 119 dans `DOCUMENTATION_TOTALE.md`.
- `mobile/www/index.html` : bouton `#btn-dev-feed-toggle` place juste a cote de `#btn-dev` dans l'en-tete en haut a droite, avec `aria-controls` et `aria-expanded`.
- `mobile/www/css/app.css` : style du bouton de bascule, etat actif et compactage sur petit ecran. Le panneau reste un overlay fixe : aucune structure fixe n'est decelee a l'ouverture ou a la fermeture.
- `mobile/www/js/app.js` : `syncFeedToggle()` synchronise `aria-expanded`, `toggleDevFeed()` ouvre au premier clic et ferme au second ; le bouton n'est visible que si le jeton developpeur est present. Les fermetures par bouton explicite, backdrop et Escape restent operationnelles et mettent aussi l'etat du bouton a jour.
- Verification navigateur : deux clics successifs ont ouvert puis ferme le flux sans deplacer `.topbar` (x=0, y=0, w=780, h=117 constant), `aria-expanded` coherent, 0 erreur console. Les trois autres sorties (close, backdrop, Escape) ont ete confirmees.
- Strictement local : aucun push, Render, APK final ou publication.


## 12. Flux live renforce et mode developpeur terminal (regle 121)

- Regle 121 ajoutee apres la regle 120 dans `DOCUMENTATION_TOTALE.md`.
- Flux lateral developpeur : indicateur `● EN COURS` / `✓ TERMINÉ`, horodatage `MAJ hh:mm:ss`, barre de progression et etapes numerotees avec etats termine/en cours/en attente.
- Mode developpeur : cadre terminal compact, barre de titre sombre, interrupteurs visuels ON/OFF sur les cases a cocher et `aria-pressed` sur les tuiles de maintenance. La geometrie fixe du panneau, les gestionnaires et les cles localStorage sont inchanges.
- Correction de concurrence reelle : `_merge_json()` utilise des fichiers temporaires uniques avec retries et `os.replace`; les tests isolent desormais les 11 chemins d'etat dans `tmp_path`.
- Verification : `node --check`, `py_compile`, pytest 63 verts, `npm run check` et `npm run verify` au vert, RESULTAT: SAIN, 120 regles MD uniques.
- Strictement local : aucun push, aucun Render, aucun APK compile/signe, aucune publication.


## 13. Actions Supprimer / Archiver sur le flux live (regle 122)

- Regle 122 ajoutee apres la regle 121 dans `DOCUMENTATION_TOTALE.md`.
- Chaque entree du flux lateral du developpeur affiche desormais `Archiver` et `Supprimer`, visibles uniquement pour une surface developpeur/admin authentifiee.
- La suppression demande une seconde clique `Confirmer ?` en ligne, retire l'entree immediatement et persiste son identifiant dans `cr_feed_deleted`.
- L'archivage conserve l'entree avec tache, texte et horodatage dans `cr_feed_archive`, puis la retire de la vue active ; la vue archives possede son propre bouton de fermeture, le fond et Echap.
- Nouveaux identifiants stables calcules depuis la tache, le texte et l'index : chaque mise a jour du flux rend les nouvelles entrees immédiatement actionnables.
- Geometrie fixe du flux intacte ; verification navigateur : 6 entrees, 12 boutons, persistence apres rechargement, topbar identique ouvert/ferme, 0 erreur console.
- Verification : `node --check`, `py_compile`, 63 pytest verts, `npm run check` et `npm run verify` au vert, RESULTAT: SAIN, 121 regles MD uniques.
- Strictement local : aucun push, aucun Render, aucun APK compile/signe, aucune publication.


## 14. Musique locale en boucle et clics de jeu (regle 123)

- Regle 123 ajoutee apres la regle 122 dans `DOCUMENTATION_TOTALE.md`.
- Nouvelle piste locale `mobile/www/audio/golden-beast-ambient.weba` (WebM audio, 4 807 423 octets), jouee en boucle continue avec `loop=true` et lancee apres la premiere interaction autorisee par le navigateur. Les trois anciennes ambiances generatives (zen/douceur/eveil) sont retirees.
- `cr_sound_prefs` est preserve : anciens choix d'ambiance ignores sans effacer les preferences de musique, de clics et de volume. Le panneau affiche desormais un libelle statique « Musique du projet ».
- Curseur de volume personnalise pilote par `--vol` : remplissage exact jusqu'au bord droit a 100 %, sans espace vide. La musique suit une rampe `requestAnimationFrame` de 180 ms et les clics utilisent `setTargetAtTime`.
- Cinq clics distincts (`clickSoft`, `clickTap`, `clickChime`, `clickTick`, `clickToggle`) sont repartis par `uiClick()` selon le type d'element, avec garde-fou anti-chevauchement de 45 ms.
- Verification navigateur : audio `paused=false`, `loop=true`, source correcte ; a 100 % la barre est pleine ; en descendant a 30 %, volume 0.62 -> 0.3485 (80 ms) -> 0.186 (260 ms). Capture d'ecran validée, 0 erreur console.
- Verification : `node --check`, `py_compile`, 63 pytest verts, `npm run check` et `npm run verify` au vert, RESULTAT: SAIN, 122 regles MD uniques.
- Strictement local : aucun push, aucun Render, aucun APK compile/signe, aucune publication.


## 15. Archivage complet, contrôle Supprimer/Garder et flux instantané (règle 124)

- Règle 124 ajoutée après la règle 123 dans `DOCUMENTATION_TOTALE.md`.
- « Tout archiver » déplace toutes les entrées actives vers l'archive en une seule action : 0 entrée restée active, 6 archivées, 6 marquées comme traitées lors du test navigateur.
- Chaque entrée archivée possède `Garder` (restitution propre dans le flux actif) et `Supprimer` (confirmation en ligne puis retrait définitif de l'archive). La vue archives conserve son bouton de fermeture, le fond et Échap ; la géométrie fixe du flux est inchangée.
- Identifiants stables calculés depuis la tâche, le texte et l'index : une nouvelle commande produit de nouveaux identifiants, donc de nouvelles entrées immédiatement actionnables, sans réveiller les entrées archivées ou supprimées.
- Rafraîchissement immédiat : interrogation de `travail_live.json` toutes les 1,5 s, plus déclencheurs `cr-feed-update`, `focus` et `visibilitychange` sur le flux latéral et la page `travail.html`.
- Chaque étape affiche en bas une barre compacte avec pourcentage calculé depuis le texte (`terminé` = 100 %, `en cours` = 50 %, `en attente` = 0 %, ou pourcentage explicite).
- Vérification : `node --check`, `py_compile`, 63 pytest verts, `npm run check` et `npm run verify` au vert, RESULTAT: SAIN, 123 règles MD uniques.
- Strictement local : aucun push, aucun Render, aucun APK compilé/signé, aucune publication.


## 16. Conformite Clash Royale, Decks et antidote developpeur (regle 125)

- Regle 125 ajoutee apres la regle 124 dans `DOCUMENTATION_TOTALE.md`.
- Recherche en ligne partiellement possible : page officielle Supercell joignable, regles exactes du deck non exposees ; la regle est donc formulee prudemment a partir des contraintes donnees par Youssef, sans affirmation non verifiee.
- Generation : modes `Mes cartes`, `Toutes les cartes` et `Selon mon niveau de roi` ; 8 cartes, au plus 2 evolutions, 2 heros maximum (dont 1 champion) et 3 cartes speciales au total. Les formes speciales ne sont ajoutees que si la carte les possede reellement ; les objets sont clones pour eviter toute contamination entre les 9 decks.
- Carte jaune : `removeFromDeck()` nettoie `state.deckBuild`, `state.locked` et `state.excluded` a chaque retrait (table, remplacement, vidage, bascule verrou/exclusion, assistant), puis rafraichit le catalogue et les suggestions.
- Decks : en-tetes alignes en grille fixe (rang 30 px, note 58 px, suppression 28 px), cartes a hauteur egale, courbe separee de celle du constructeur, explications de strategie en francais et lien direct `https://link.clashroyale.com/deck/fr?deck=...` sur chaque deck.
- Poison & Antidote : nouveau panneau developpeur AMR League avec retrait d'un joueur et reset general, servis par `POST /api/amr/admin/remove` et `/api/amr/admin/reset` (jeton admin exige, confirmation cote client, rafraichissement du classement).
- Confort : barre superieure droite bleue marine, pastille fixe `RS Professionnel`, flux lateral sans defilement horizontal, masquage automatique du panneau musique et du cadre 8 cartes au scroll descendant (retour au scroll montant).
- Verification navigateur : synthese des retraits de carte, 9 decks conformes, Deck 3 aligne, flux sans debordement, bascule du flux sans deplacement de la topbar, masquage au scroll, endpoint AMR 403 sans jeton et 404 avec jeton pour un joueur inexistant, 0 erreur console.
- Verification : `node --check`, `py_compile`, 64 pytest verts, `npm run check` et `npm run verify` au vert, RESULTAT: SAIN, 124 regles MD uniques.
- Strictement local : aucun push, aucun Render, aucun APK compile/signe, aucune publication ; sauvegarde miroir unique a executer en fin de lot.


## 17. Flux local vide apres tache (regle 126)

- Regle 126 ajoutee apres la regle 125 dans `DOCUMENTATION_TOTALE.md`.
- `renderDevFeed()` detecte la fin d'une tache : il vide titre, detail, horodatage, indicateur, barre et etapes, ajoute la classe `idle` et remet la progression a 0 %, sans jamais fermer le panneau automatiquement.
- En position inactive, le panneau n'affiche plus que `Aucune tâche en cours.` ; les metadonnees et la progression sont masquees par CSS, sans modifier la geometrie fixe ni les archives.
- `travail.html` applique la meme logique : la carte `Travail en cours` indique `Aucune tâche en cours` et les etapes sont videes des que le statut n'est plus actif.
- Verification navigateur : ouverture avec tache active puis bascule vers `termine_local`, le panneau reste ouvert mais son contenu est vide ; la fermeture reste manuelle via le bouton du header, le bouton interne, le fond ou Echap, 0 erreur console sur les deux onglets.
- Strictement local : aucun push, aucun Render, aucun APK compile/signe, aucune publication ; une seule sauvegarde miroir en fin de lot.


## 18. Déploiement complet (27 novembre 2026)

- Version déployée : **2.2.16 / build 101**, `noticeId` `2026-11-27-v2.2.16-b101`.
- Deux pushes GitHub sur la branche `main` du dépôt privé : `4cd332d` (v2.2.15/build 100) puis `a9c7433` (correctif synchronisation, v2.2.16/build 101). Render redéploie à chaque push.
- Correction : `live_status()` détecte l'hôte public et compare au manifeste local au lieu d'un auto-appel HTTP bloqué ; test `test_live_status_synced_on_public_host` ajouté.
- Vérifications : `/api/version` public aligné, `/api/live/status` public `synced: true`, APK public hash identique à `downloads/app.apk`.
- Le miroir `deploy_ready` est propre après les pushes. Aucun secret ni donnée membre n'a été commité.
