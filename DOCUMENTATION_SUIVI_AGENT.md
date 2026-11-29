# DOCUMENTATION_SUIVI_AGENT.md — The Golden Beast / The Black Beast

Date de référence : **2026-11-27**
Version courante du projet : **2.3.0** (build **111**, versionCode **111**, synchronisé depuis `version.json`)
Source de vérité : `C:\Users\youssef\Desktop\dossier complet github\02_THE_GOLDEN_BEAST\source`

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
robocopy "C:\Users\youssef\Desktop\dossier complet github\02_THE_GOLDEN_BEAST\source" "C:\Users\youssef\Desktop\The Black Beast - SAUVEGARDE" /MIR
robocopy "C:\Users\youssef\Desktop\dossier complet github\02_THE_GOLDEN_BEAST\source" "C:\Users\youssef\Desktop\The Black Beast - SAUVEGARDE" /L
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


## 19. Règles 127 à 133 — recherche web, audio local, mises à jour propres et decks continus (27 novembre 2026)

- Règles **127-133** ajoutées après la règle 126 dans `DOCUMENTATION_TOTALE.md` : recherche web ciblée avant modification et efficacité ; musique embarquée dans les assets/APK sans 4G répétée ; génération illimitée de decks par lots de 5 ; deck en cours Évolution/Héros avec proposition immédiate ; message de mise à jour soigné ; flux direct affiché dès l'audit à 0 % avec barre de pourcentage ; notification de mise à jour insistante et mise à jour automatique en un clic.
- Recherche web ciblée effectuée : page officielle Supercell Clash Royale consultée (jeu de cartes, Évolutions) et documentation Android officielle sur `assets/` / `res/raw/` confirmant l'embarquement local des ressources. Les détails chiffrés de composition du deck n'ont pas pu être extraits des sources ouvertes ; les contraintes fournies par Youssef sont appliquées sans invention de règle.
- Audio : `mobile/www/audio/golden-beast-ambient.weba` reste la source unique, déjà incluse dans l'APK via `assets.srcDirs = ['../../www']`. `scripts/build.py` vérifie désormais la présence du fichier et la configuration Android. Note ajoutée dans `mobile/android/architecture/LOCAL_AUDIO.md` et liée depuis le README d'architecture.
- Mise à jour : panneau redessiné (titre lisible, message court, bouton « Mettre à jour », fermeture par bouton/Échap), plus de détails techniques exposés. Le bouton unique déclenche soit le téléchargement/installation natif, soit un vidage du cache local et un seul rechargement web avec garde anti-boucle (`cr_update_applied_once`).
- Decks : `#deck-limits` n'affiche plus « Spéciaux », seulement « Évolution » et « Héros », chacun cliquable pour proposer cinq decks complets autour de la carte sélectionnée en utilisant toutes les cartes. La génération « tout simplement » ajoute désormais des lots illimités de 5 decks avec rotation du pool, signatures vues et bouton de réinitialisation.
- Flux direct : `travail_live.json` mis à jour dès l'audit initial à 0 %, puis à chaque étape ; `travail.html` et le flux latéral affichent les pourcentages en bas de chaque étape. La boîte reste visible jusqu'au retrait manuel (règle 126).
- Tous les changements sont strictement locaux : aucun push, Render, APK final, publication ni resynchronisation `deploy_ready`.


## 20. Flux direct fiable et selection souris developpeur (28 novembre 2026)

- Regle 134 ajoutee apres la regle 133 dans `DOCUMENTATION_TOTALE.md`.
- Flux direct fiabilise : actualisation toutes les 1,5 s avec horodatage, garde anti-chevauchement, anti-sonde toutes les 2 s et relance automatique si une mise a jour a ete manquee. La boite reste visible jusqu'au retrait manuel par le developpeur; le contenu est vide entre deux commandes et se remplit des la commande suivante.
- Outil developpeur `Selection souris` : bouton reserve au developpeur dans le panneau, tracé d'un rectangle style Windows (bleu translucide + bordure nette), coordonnees `pageX/pageY`, `clientX/clientY`, largeur/hauteur, scroll, taille de la fenetre et du document, et elements/selecteurs présents dans la zone.
- Coordonnees page calculees explicitement depuis `clientX/clientY + scrollX/scrollY` pour rester exactes apres defilement; resultat affiche, copiable et enregistre dans `cr_rect_selection`.
- Sortie garantie par Echap, bouton fermer, bascule du bouton ou fermeture du panneau developpeur; la géométrie des elements fixes et l'utilisation normale du site restent inchangées.
- Boucle locale verifiee : `npm run check`, `npm run verify`, tests Python, `node --check`, navigateur sans erreur console et capture d'ecran du tracé.

## 21 — Sept lots consecutifs, confort et outils developpeurs (28 novembre 2026)

- Regle 135 ajoutee apres la regle 134 : execution locale continue des sept lots, recherche web ciblee avant modification, flux direct fiable des la seconde 0 sans gel ni fermeture prematuree, et une seule sauvegarde miroir finale.
- Recherche web : MDN prefers-color-scheme et prefers-reduced-motion, Android Play Core (mises a jour flexible/immediate), page officielle Supercell Clash Royale. Les regles numeriques exactes du jeu n'ont pas ete inventees.
- Lots 2 a 6 implementes dans le front local : themes royale-dark/light/golden, recherche universelle, accessibilite, icone audio discrete et mute rapide, outils decks (archetype, remplacement de case, diagnostic, comparateur, favoris, historique, notes), fiches d'arenes locales, simulateur de points, antidote local et AMR, badge de mise a jour et apercu membre.
- Nouveaux modules locaux : js/gb-core.js, js/gb-decks.js, js/gb-arena.js, js/gb-dev.js et android/architecture/FLUTTER_BRIDGE.md.
- Bug corrig pendant la verification : goTo() passait une fonction a reveal() sans l'executer, provoquant une TypeError ; correction dans gb-core.js. Les outils de deck apparaissent apres le rendu asynchrone et ont ete verifies apres attente.
- Verification navigateur : recherche 'arch' renvoie cartes, evolutions, heros, champions, decks conseilles et outils ; generation de 5 decks avec filtre cycle ; remplacement et retrait de case avec surlignage efface ; comparateur, note, favori, historique, simulateur, test de notification et verification d'assets sans erreur console.
- Aucun deploiement : ni git push, ni Render, ni compilation/signature APK, ni publication, ni resynchronisation deploy_ready.


## 22. Application locale des idées 161-330 (22 novembre 2026)
- Règle 136 ajoutée après la 135 : exécution continue des 170 idées sans doublon, flux direct actif dès la seconde 0, refonte Constructeur / Sélection cartes, temps réel avec départ et IP développeur uniquement, et une seule sauvegarde miroir finale.
- Modules locaux ajoutés : gb-builder-advanced, gb-presence-advanced, gb-member-advanced, gb-dev-advanced (JS/CSS), plus endpoints développeur /api/online/dev/state, /log, /cleanup et FLUTTER_READINESS.md.
- Bugs corrigés : paintInfo absent, contrat /api/online/dev (users au lieu de members), boucle MutationObserver, racine constructeur détachée, ordre des arguments qs/qsa, helper qs remplacé par document.querySelector dans isDecksActive.
- Contrôles locaux : node --check, py_compile, pytest verts, npm run check / verify RESULTAT: SAIN, 2.2.16/build 101, aucune géométrie fixe modifiée.
- Aucun déploiement : pas de git push, Render, APK externe, publication ni resynchronisation deploy_ready.


## 23. Cycle local 36-52 — 220 idées RoyaleAPI (431-650)

- Règle 137 ajoutée après la 136 : applications des idées 431-650 sans doublon, données de démonstration localement étiquetées, aucune statistique officielle inventée,entrées/sorties garanties, flux direct de 0 % à OK, contrôles puis une seule sauvegarde miroir.
- Cinq nouveaux modules locaux ajoutés : gb-meta-explorer, gb-profile-clan, gb-war-arena-events, gb-generator-social, gb-finishing-advanced (JS + CSS ES5 scopés, drapeaux de chargement).
- Vérifications : node --check sur 10 modules JS, py_compile, 71 pytest verts, npm run check puis npm run verify → RESULTAT: SAIN, version locale/Render 2.2.16/101, notice identique, 136 règles MD uniques, identité OK.
- Incident local : le serveur Flask de fond a été interrompu par timeout (SIGTERM) pendant la vérification ; il a été relancé puis npm run check est repassé au vert. Aucun déploiement effectué.


## 24 — Séquence ordonnée T01-T18, corrections UI et audit Flutter local (28 novembre 2026)

T01-T18 ont été exécutés dans l'ordre strict, uniquement en local. Le flux direct a été actif dès la seconde 0 avec progression continue jusqu'à `OK`, sans fermeture prématurée ni défilement horizontal. La règle 139 a été ajoutée après la 138.

Corrections UI : les lanceurs flottants (Membre, Méta local, Finitions & qualité, Guerre/Arènes, Profils & Clans, Générateur social) sont regroupés dans un dock unique encadré (`gb-launcher-dock.css`, `gb-launcher-dock.js`) avec entrée/sortie fiables (bouton, clic extérieur, Échap). La barre d'en-tête (audio, recherche, préférences, mode développeur, flux direct) a été replacée au-dessus de l'identité protégée : `meta-right` se termine à y=30 et la marque commence à y=34 ; la géométrie du `topbar` reste 780×117.

Vérifications fonctionnelles : atelier Decks (Constructeur et Sélection cartes) ouvert/fermé proprement, temps réel et console développeur sans régression, audio local `audio/golden-beast-ambient.weba` en boucle, 0 erreur console, 0 débordement horizontal, 10 drapeaux de readiness vrais.

Audit Flutter/Android Studio local : Flutter, Dart et Java absents du PATH ; Android Studio installé mais SDK/JDK non exposés ; aucun `gradlew.bat` ; `versionCode 101` / `versionName 2.2.16` cohérents. Les notes sont dans `mobile/android/architecture/FLUTTER_READINESS.md`. Aucune installation, compilation, signature ni publication n'a été effectuée.

Contrôles : `node --check` sur 13 fichiers JS, `py_compile`, 71 pytest verts, `npm run check` et `npm run verify` → RESULTAT: SAIN (version locale/Render 2.2.16/build 101, noticeId identique, `deploy_ready` propre, sauvegarde OK, 138 règles MD uniques, identité OK). Une seule sauvegarde miroir `robocopy /MIR` a été effectuée après vérification. Aucun `git push`, déploiement Render, APK externe ni publication.

## 25. Regle 140 — anti-decalage et parametres valides
- Regle 140 ajoutee apres 139 : aucun nouvel element ne doit decaler l'interface ou modifier les reglages deja valides par Youssef.
- Zones protegees isolees avec `isolation:isolate` via `mobile/www/css/gb-zone-guard.css` : marque/couronne, en-tete, dock, navigation, RS Professionnel et flux developpeur.
- `contain` deliberation evite sur les elements fixes afin de ne pas creer de bloc contenant et ne pas deplacer la geometrie validee.
- Verification non destructive : rectangle identique avant/apres, preferences inchangees (`cr_theme=golden`, `cr_font_scale=90`, `cr_contrast=high`, `cr_reduce_motion=on`, `cr_sound_prefs` volume 0.44), 0 erreur console, 0 debordement horizontal.
- Controles locaux : `node --check` sur 13 fichiers JS, `py_compile`, 71 tests verts, `npm run check` + `npm run verify` RESULTAT: SAIN, 139 regles MD uniques.
- Aucun deploiement : ni git push, ni Render, ni APK/iOS final, ni publication.


## 26. Regle 141 - suppression des ateliers flottants et integration des vues
- Regle 141 ajoutee apres la regle 140 : retrait de la boite flottante « Ateliers Locaux » et des boutons flottants parasitaires de l'interface publique.
- `mobile/www/css/gb-ui-integration.css` et `mobile/www/js/gb-ui-integration.js` crees et lies dans `mobile/www/index.html` apres les fichiers de garde-fou.
- Les outils sont integres dans les vues dediees : Analyse/Meta, Decks, Arenes, En ligne, avec une barre technique reserveee au mode developpeur.
- Les regles 1 et 2 sont preservees : flux direct actif des la seconde 0, 7 etapes a 100 %, zero decalage des zones protegees et parametres valides inchangees.
- Verification navigateur : dock et lanceurs flottants caches 0x0, 5 barres integrees et 11 boutons, rectangle identique, 0 erreur console, 0 debordement horizontal.
- Controles : `node --check` sur 14 fichiers JS, `py_compile`, 71 pytest verts, `npm run check` + `npm run verify` RESULTAT: SAIN, 140 regles MD uniques.
- Aucun deploiement : ni git push, ni Render, ni APK/iOS final, ni publication, ni resynchronisation deploy_ready.


## 27. Regle 142 — audit retrospectif, finder Tournois, Selection cartes et zone basse

- Regle 142 ajoutee immediatement apres la regle 141 avant `## SOMMAIRE` dans `DOCUMENTATION_TOTALE.md` (haut numero 142, 141 regles uniques retenues par le controle qualite car la regle 88 est historiquement absente).
- Audit source : le finder Tournois existait dans `mobile/www/index.html` (lignes 742-754 : `#finder-tabs`, `#finder-panel`, `#btn-finder-refresh`, `#finder-list`) mais etait masque par `app.js` pour les niveaux < 5 ; la logique `loadFinder()` restait presente. Le detecteur Collision etait un bouton public du constructeur ; les libelles `Activite` etaient disperses dans les modules presence/finitions.
- Restauration locale : `mobile/www/css/gb-restore-finder.css` et `mobile/www/js/gb-restore-finder.js` crees puis lies apres `gb-ui-integration.css` / `gb-ui-integration.js`. Le finder est force visible pour tous (`body.finder-restored`), avec 4 decks clairement etiquetes `demonstration locale`, 8 cartes alignees, elixir moyen, archetype francais, liens copier/ouvrir `https://link.clashroyale.com/deck/fr?deck=...`, aucun chiffre officiel invente.
- `Selection cartes` est desormais un bloc riche et interactif dans Decks (`#gb-restore-selection`) : 36 cartes selectionnables, filtres cout 0-9+, Evolution/Heros/Sorts, images locales, ajout en un clic. Le detecteur Collision est uniquement dans le panneau developpeur (`#gb-restore-collision`) ; le bouton public est masque. `RS Professionnel` reste fixe et devient cliquable pour revenir a l'accueil. Les libelles parasites `Activite` sont masques.
- Regle 1 respectee : flux direct actif des la seconde 0, barre de pourcentage continue, aucun gel, aucun defilement horizontal, aucune fermeture avant `OK`. Regle 2 respectee : themes/contraste/taille de police/audio/jeton developpeur preservés, zones protegees inchangees (topbar 780x117, nom/couronne x293 y34, meta-right fin y30, nav basse x195 y773, rs-pro x10 y719, flux x426 y108), 0 erreur console, 0 debordement horizontal.
- Verifications : `node --check` sur tous les JS, `py_compile` sur backend/scripts, `npm run check` exit 0 (71 pytest verts), `postcheck` → `npm run verify` RESULTAT SAIN, version locale/Render 2.2.16/build 101, noticeId identique, deploy_ready propre, sauvegarde OK, 141 regles MD uniques, identite OK. Aeronef non compile, aucun deploiement.


## 28. Regle 143 — audit complet et son de fin local

- Regle 143 ajoutee apres la regle 142, avant `## SOMMAIRE` dans `DOCUMENTATION_TOTALE.md`.
- Audit source vs `C:\Users\youssef\Desktop\The Black Beast - SAUVEGARDE` : `SRC_ONLY 0`, `BAK_ONLY 0` ; 15 fichiers `.pyc` generes sous `build\*\localpycs` laisses en place, aucune suppression risquee.
- Tri : retraits volontaires documentes (dock flottant -> outils integres, musique generative -> piste locale, doublon `.webm` supprime) ; element essentiel perdu = son de fin de mise a jour uniquement genere par Web Audio.
- Restauration : `mobile/www/audio/update-complete.wav` (37 528 octets, 22050 Hz mono 16 bits, ~0,85 s) embarque localement, aucun reseau/4G.
- `mobile/www/js/sounds.js` : `END_TRACK`, `endAudio`, `playUpdateEnd()` avec volume `volume*0.75` et `.play()` capture ; `updateDone()` prefere le fichier local quand `sfxOn`, sinon repli Web Audio. `safeVibrate()` protege `navigator.vibrate` par `userActivation`.
- `scripts/build.py` valide les deux fichiers audio locaux ; `mobile/android/architecture/LOCAL_AUDIO.md` documente la piste d'ambiance et le son de fin.
- Regles 1/2 respectees : flux direct des la seconde 0, zero decalage, paramètres valides et zones protegees inchanges (`cr_theme=light`, `cr_font_scale=90`, `cr_contrast=high`, `cr_reduce_motion=on`, volume 0.44).
- Verifications : `node --check` sur tous les JS, `py_compile`, 71 pytest verts, `npm run check` / `npm run verify` RESULTAT: SAIN, version locale/Render 2.2.16/build 101, 142 regles MD uniques, navigateur 0 erreur console et 0 debordement horizontal.
- Deploiement : aucun. Aucun git push, Render, build APK/iOS final ou publication ; aucune resynchronisation `deploy_ready`.


## 29. Regle 144 — Refonte structurée du Mode Constructeur

- Regle 144 ajoutee immediatement apres la regle 143 et avant `## SOMMAIRE` dans `DOCUMENTATION_TOTALE.md`.
- `mobile/www/js/gb-builder-advanced.js` : `renderBuild()` restructure le panneau en trois blocs de meme niveau — `Composition & Roles`, `Compteurs & Equilibre`, `Variantes & Echange` — avec titres, marges, alignement et lisibilite soignes. La barre d'actions dupliquee (Conserver / Annuler / Copier en double) a ete supprimee ; une seule barre de pied reste (`preview-toggle`, `copy-deck`, `clear-ask`, `keep`, `cancel`). Tous les gestionnaires `data-act` et `data-ctl` sont preserves.
- `mobile/www/css/gb-builder-advanced.css` : grille locale `repeat(auto-fit, minmax(230px,1fr))`, `gap:10px`, `align-items:start`, `isolation:isolate`, cartons cadre bleu marine/or, titres dores centres, gardes `max-width`/`overflow`, `.gb-adv-actions-inline { display:none !important; }`, colonne unique sous 480px. Aucune modification des zones critiques ni de la geometrie fixe.
- Verification navigateur : 3 blocs de largeur egale, empiles sur viewport etroit, 0 debordement horizontal, 0 erreur console, preferences validees intactes (`cr_theme=light`, `cr_font_scale=90`, `cr_contrast=high`, `cr_reduce_motion=on`, volume audio 0.44), zones protegees inchangees.
- Controles locaux : `node --check` sur JS, `py_compile`, 71 pytest verts, `npm run check` exit 0, `npm run verify` RESULTAT SAIN, version locale/Render 2.2.16/build 101, 143 regles MD uniques, identite OK.
- Aucun `git push`, Render, build APK/iOS final ou publication ; aucune resynchronisation `deploy_ready`.


## 30. Deploiement autorise v2.2.17 build 102

- Accord explicite de Youssef recu pour un cycle complet : version, notes, APK test, synchronisation, commit/push et verification Render.
- Version publiee localement : 2.2.17, build 102, versionCode Android 102, noticeId `2026-11-28-v2.2.17-b102`.
- Contenu livre : barre d'outils aerée sans fond bleu, titre et couronne degages, radar de synergie du deck a 4 axes avec suggestion locale ciblee, son de fin de mise a jour embarque sans 4G, parametres et zones critiques preservés.
- Verification locale : node --check JS, py_compile backend/scripts, 71 pytest verts, npm run check / npm run verify RESULTAT SAIN apres synchronisation Render.
- APK test compile et signe localement : `ClashIntelligence-v2.2.17-b102.apk`, 38 787 985 octets, SHA-256 `b2536ee3508552506702064f513de6d88179790cd4ff244c92f107d769c93692`.
- Une seule sauvegarde miroir `robocopy /MIR` apres verification, puis rapport final francais avec procedures de test sur telephone.
- Aucune nouvelle regle ajoutee pour ce cycle de deploiement.


## 31. Deploiement autorise v2.2.19 build 104 - panneau de mise a jour et correctif badge

- Accord explicite de Youssef pour implementer localement le panneau d'installation avec fallback propre puis publier sur tous les cotes.
- Panneau refondu : un seul bouton primary « Installer la mise a jour », fallback visible « Ouvrir le lien APK », action separee « Actualiser l'affichage », progression reelle via `downloadStatus`, timeout 90 s, aucun double rechargement.
- Correctif source : `clearUpdateBadge()` appele dans `closeUpdatePanel()` pour preservr `clearAppBadge` exige par quality_check.py ; aucune modification du fichier de controle.
- Version 2.2.19, build 104, versionCode Android 104, noticeId `2026-11-28-v2.2.19-b104`.
- APK test compile et signe : `ClashIntelligence-v2.2.19-b104.apk`, 38 788 212 octets, SHA-256 `19b24db60bb5ce1d6d975b8a84c040c141613feda43e51ce83d97915145482c0`.
- deploy_ready synchronise avec exclusions des secrets/artefacts, commit `eb7455d` pousse sur origin/main, statut final propre ; depot racine non touche.
- Verification Render : `/api/version` 2.2.19/104 avec notice correcte, `/api/live/status` synced:true, hash APK public identique au local.
- Verification locale : node --check JS, py_compile backend/scripts, 71 pytest verts, npm run check / npm run verify RESULTAT SAIN, 144 regles MD uniques, identite OK, compte a rebours robuste OK, qualite OK.
- Aucune nouvelle regle ajoutee pour ce cycle de deploiement.


## 32. Cycle GitHub v2.2.20 build 105 — option de téléchargement et catégorisation

- Version publiée localement puis sur Render : 2.2.20, build 105, noticeId `2026-11-28-v2.2.20-b105`.
- Option ajoutée dans le panneau de mise à jour : bouton `🐙 Télécharger sur GitHub` (`#up-github`) ouvrant la page des versions GitHub via le pont natif Android, puis `window.open`, puis repli `location.href`. L'état du panneau et le toast restent propres.
- APK signé : `ClashIntelligence-v2.2.20-b105.apk`, 38 788 326 octets, SHA-256 `fcbb1ccc6f6f5a016a18655927f5708041961c23e74060c97aad0dcd10f844d4`, copié dans `downloads/app.apk` et `deploy_ready/downloads/app.apk`; trois hashes identiques.
- Release GitHub `v2.2.20-b105` créée (id `461306331`) avec corps complet reconstruit à partir de `data/update_history.json` (21 161 caractères) et asset APK vérifié une seule fois, taille 38 788 326, état `starter`.
- Dépôt catégorisé : description mise à jour et topics `clash-royale`, `android`, `deck-builder`, `flask`, `mobile-app`, `the-golden-beast`.
- `deploy_ready` synchronisé avec exclusions des secrets/artifacts, commit poussé sur `origin/main`, statut final propre. Aucune URL distante ni token affiché ou modifié.
- Render vérifié : `/api/version` 2.2.20/105, `/api/live/status` synced true, hash de `/download/app.apk` identique à l'APK local (après attente de la prise en compte du push).
- Contrôles locaux : `node --check`, `py_compile`, 71 pytest verts, `npm run check` et `npm run verify` → RESULTAT: SAIN, 144 règles MD uniques, identité OK, countdown robuste, background update OK, quality OK. Avertissement DEP0190 cosmétique.
- Aucune nouvelle règle ajoutée pour ce cycle de déploiement. Aucun build iOS ni publication du dépôt racine dans cet environnement Windows.


## 33. Regle 147 — Edge prioritaire et message de mise a jour strict (v2.2.20)

- Regle 147 ajoutee apres 146 avant `## SOMMAIRE` : pour toute tache web ou connexion a un compte (YouTube, GitHub ou autre), ouvrir et utiliser le navigateur Edge personnel de Youssef, jamais le navigateur prive integre de l'agent, sans capturer ni stocker d'identifiants.
- `mobile/www/index.html` : `#up-strict` ajoute au panneau de mise a jour ; boutons About `#about-android-install`, `#about-android-github`, `#about-ios-github` ajoutes pour l'installation native ou le lien GitHub.
- `mobile/www/js/app.js` : `showUpdateCta()` affiche le message strict sur application deja installee et choisit le libelle d'action selon la presence du pont natif ; `closeUpdatePanel()` masque le message ; les boutons About declenchent soit `startNativeUpdate()` via `AndroidBridge.call(method,payload)` (`downloadUpdate` -> `downloadStatus` -> `installUpdate`), soit `openExternalUrl(githubReleasesUrl())`.
- Verification navigateur : stations et prefs proteges inchanges (topbar 740x117, nom/couronne x273 y34, meta-right x297 y4, nav basse x185 y762), `overflow=0`, 0 erreur console.
- Verifications locales : `node --check app.js`, `py_compile` backend/scripts, `npm run check` et `npm run verify` exit 0 avec RESULTAT: SAIN, 71 pytest verts, 146 regles MD uniques, version locale/Render 2.2.20/build 105, notice identique, deploy_ready propre, sauvegarde OK, identite OK, compte a rebours robuste OK, mise a jour arriere-plan OK, quality OK.
- Travail strictement local pour cette demande : aucun git push, Render, APK final, publication ni resynchronisation deploy_ready.

## 34. Deploiement autorise v2.2.21 build 106 - message strict et boutons About

- Version publiee : 2.2.21 / build 106, noticeId `2026-11-28-v2.2.21-b106`.
- Correctif decrit : message de mise a jour strict pour les applications deja installees, avec installation native directe via `AndroidBridge.call('downloadUpdate'...)`, `downloadStatus` et `installUpdate`.
- About Android : `#about-android-install` declenche l'installation native, `#about-android-github` ouvre la page GitHub des versions. About iOS : `#about-ios-github` ouvre la meme page GitHub.
- Regle 147 : navigateur Edge personnel prioritaire pour toute tache web ou connexion a un compte ; aucunes identifiants capturees ou stockees.
- Encodage UTF-8 propre, `node --check` sur tous les JS, `py_compile`, `npm run check` et `npm run verify` au vert : RESULTAT SAIN, 71 pytest, 146 regles MD uniques, version locale/Render 2.2.21/106, notice identique, deploy_ready propre, sauvegarde OK, identite et controles de qualite OK.
- APK : `ClashIntelligence-v2.2.21-b106.apk`, 38 788 681 octets, SHA-256 `b9ebb2179e344976bf4586c7290886c346359a48afef678ac7f65a9f0468ea19`, copie dans `downloads/app.apk` et `deploy_ready/downloads/app.apk`, hashes identiques.
- GitHub : release `v2.2.21-b106` id `461356279` avec asset APK verifie ; catalogue du profil mis a jour et verifie.
- Render : `/api/version` 2.2.21/106, `/api/live/status` synced true, hash APK public identique au local.
- Aucun git push hors `deploy_ready`, aucun build iOS (Windows sans macOS/Xcode/signature Apple), aucun secret ni URL distante/token affiche ou modifie.


## 35. Diagnostic de mise a jour native - 28 novembre 2026

- Probleme : une mise a jour en ligne (Render/GitHub) n'apparaissait pas dans l'APK deja installe.
- Cause : `mobile/android/app/src/main/java/com/youssef/clashintel/MainActivity.java` demarrait WebView sur `file:///android_asset/index.html` au lieu du site en ligne ; l'APK utilisait donc ses assets embarques figes (ancienne interface et ancien `version.json`).
- Correctif local : demarrage remote-first via `web.loadUrl(REMOTE_URL)`, repli hors ligne conserve par `onReceivedError` vers les assets locaux, serveur public par defaut dans `getConfig()`, et `serverBase()` JS ignore les adresses locales en mode `file://`.
- Verifications : `node --check` app.js OK, `py_compile` backend/scripts OK, `npm run check` et `npm run verify` RESULTAT SAIN, 71 pytest verts, 146 regles MD uniques, version locale/Render 2.2.21/106 et notice identiques.
- Aucun deploiement : correctif local uniquement ; un nouvel APK doit etre compile/signe puis approuve pour que le telephone recoit le demarrage remote-first.

## 36. Deploiement du correctif APK remote-first - 28 novembre 2026

- Version : The Golden Beast 2.2.22 / build 107, noticeId `2026-11-28-v2.2.22-b107`.
- Cause corrigee : l'APK installé demarrait sur `file:///android_asset/index.html`; les deploiements Render/GitHub ne modifiaient pas le bundle deja installe.
- Correctif : demarrage WebView distant via `REMOTE_URL`, repli hors ligne conserve via `onReceivedError`, serveur public par defaut dans `getConfig()`, `serverBase()` JS ignore les adresses locales en `file://`.
- APK : `ClashIntelligence-v2.2.22-b107.apk`, 38 788 645 octets, SHA-256 `3633e8950a5be82a3ed68cdce061322691bd24773cd144cc9d5490108ee1c3b7`, copie dans `downloads/app.apk` et `deploy_ready/downloads/app.apk`.
- Deploy : `deploy_ready` commit `Deploy v2.2.22 b107 - correctif demarrage APK distant` pousse sur `origin/main`, statut propre; depot racine non touche.
- Public : `/api/version` 2.2.22/107, `/api/live/status` synced:true, `/download/app.apk` hash identique au fichier local.
- GitHub : release `v2.2.22-b107` id `461402089` avec asset APK; catalogue du profil README mis a jour (14 260 caracteres, tag present).
- Verifications : `node --check`, `py_compile`, `npm run check` et `npm run verify` RESULTAT SAIN, 71 pytest verts, 146 regles MD uniques, identite et invariants OK.
- Regle 147 respectee : navigateur Edge personnel prioritaire pour toute tache web; aucun navigateur agent utilise pour ce deploiement.
- Aucun secret, URL distante ni token affiche ou modifie. Aucun build iOS (Windows sans macOS/Xcode/signature Apple).


## 37. Distribution GitHub Releases et UX de mise a jour The Golden Beast - 28 novembre 2026

- Regle 148 ajoutee a `DOCUMENTATION_TOTALE.md` : GitHub Releases est le seul serveur de distribution ; stable uniquement ; comparaison de version ; verif taille et SHA-256 ; telechargement natif avec barre ; endpoint public `/download/app.apk` conserve.
- Ecran A propos : cartes `MISES A JOUR AUTOMATIQUES` (etat en temps reel) et `RECHERCHER MANUELLEMENT` avec bouton `VERIFIER LES MISES A JOUR`.
- `app.js` : `versionKey`, `isNewerVersion`, `setAboutUpdateStatus`, `refreshAboutUpdateStatus`, hook dans `checkVersion()`, gestionnaire du bouton manuel.
- `app.css` : styles scopes des nouvelles cartes, sans decalage ni defilement horizontal.
- Binaire renomme `TheGoldenBeast-v2.2.22-b107.apk` ; `scripts/build_apk.ps1` et `data/last_apk_build.json` adoptent la convention `TheGoldenBeast-vX.Y.Z-bN.apk`.
- Checks locaux : `npm run check` et `npm run verify` exit 0, RESULTAT SAIN, 71 pytest, 147 regles MD uniques, identite et qualite OK.

## 38. Correction critique de la mise a jour native - 28 novembre 2026

- Rapport utilisateur : erreur d'installation, barre a 100 % sans mise a jour, lien GitHub inactif.
- Causes corrigees : DownloadManager renommait le fichier en `-1.apk` alors que le pont natif memorisait le nom demande ; `window.open` dans la WebView ne ouvrait rien et bloquait le repli ; le panneau de mise a jour n'etait pas toujours affiche a l'ouverture.
- `MainActivity.java` : `downloadUpdate()` refuse toute URL non https, nettoie le nom de fichier, supprime un fichier existant du meme nom avant le telechargement et enregistre le chemin reel; `downloadStatus()` lit `COLUMN_LOCAL_URI` et conserve le chemin effectif; `installUpdate()` utilise ce chemin puis le nom puis une requete DownloadManager, avec FileProvider et ACTION_INSTALL_PACKAGE. La confirmation systeme Android reste obligatoire.
- `app.js` : `openExternalUrl()` passe par le pont natif en priorite et evite `window.open` dans la WebView; `showUpdateCta()` affiche immediatement le panneau; `startNativeUpdate() offre un repli GitHub en cas d'echec d'installation.
- Version portee a 2.2.23 / build 108 avec noticeId `2026-11-28-v2.2.23-b108`, cache service worker `blackbeast-v2.2.23`, APK `TheGoldenBeast-v2.2.23-b108.apk` (38 790 398 octets, SHA-256 `b0b9598c591c2296602de9b451b28921c830a8d217e96c451734cc77afd6a3b5`) et endpoint public `/download/app.apk` inchange.
- Regle 149 ajoutee : suggestions cochables a choix multiple a chaque tache et analyse continue du site.
- Controles : `npm run check` et `npm run verify` exit 0, RESULTAT SAIN, 71 pytest, 148 regles MD uniques; Render `/api/version` et `/api/live/status` synchronises.

## 39. Refonte UI mise a jour unique et suggestions cochables - 28 novembre 2026

- Suppression des deux boutons rouges dupliques (#btn-update-left, #btn-update-cta) dans index.html.
- Ajout d'un fond dedie #update-backdrop (z-index 95) derriere le panneau unique #update-panel (z-index 96).
- Alignement des icones et boutons Android via CSS scope (inline-flex, centrage, gap).
- Cartes suggestions cochables dans About : cases reelles, persistance localStorage cr_suggestions, compteur et bouton d'enregistrement.
- Regle 149 et regle capitale AGENTS.md renforcees : suggestions professionnelles multiples et cochables en fin de chaque projet.
- Version 2.2.24 build 109, noticeId 2026-11-28-v2.2.24-b109, APK TheGoldenBeast-v2.2.24-b109.apk (5f80b83178787a438fa9e6cb7102500345cee15656dab6ca6501e4c9aa3bf845).
- Checks locaux : generate/build/lint/pytest OK, 71 pytest, 148 regles MD uniques, identite/qualite OK.


## 40. Regles maitres 1 a 255 et refonte UI unique - 28 novembre 2026

- Regles maitres 1 a 255 integrees dans DOCUMENTATION_TOTALE.md et AGENTS.md, session unique, source de verite unique, controle Edge rule 251.
- Version 2.2.25 build 110, noticeId 2026-11-28-v2.2.25-b110, APK TheGoldenBeast-v2.2.25-b110.apk SHA-256 5a2c3a583dafe504d1c21641bb3eb303be973a18653329c19cafedf556c383b4.
- UI mise a jour unique : bouton gauche orthogonal, suppression de la cloche et du bouton rouge droite, panneau minimal avec telechargement direct et lien GitHub.
- Suggestions professionnelles cochables appliquees et forcees dans l application (localStorage cr_suggestions).
- Correctifs stabilite : analyse battlelog limitee a 30 entrees, gestionnaires DOM proteges, aucun gel au chargement.
- Checks locaux : npm run check et npm run verify exit 0, RESULTAT SAIN, 71 pytest, 255 regles MD uniques.


## 41. Mise a jour majeure 2.3.0 b111 - source de version unique

- Version 2.3.0 build 111, notice 2026-11-28-v2.3.0-b111.
- Source de version unique : manifeste distant /api/version, badges mis a jour au boot.
- Bouton À propos « Vérifier les mises à jour » : téléchargement direct avec barre ou lien GitHub.
- Ancien flux de mise a jour retire ; indicateur gauche unique conserve.
- npm run check SAIN sans serveur manuel (boot_check auto-serveur + repli statique Render).

## 42. Reconstruction native Flutter et APK veritable - 2026-11-28 17:44:12

- Architecture propre creee : `flutter_app/` (Flutter 3.50.1 / Dart 3.14.0, Android v2 embedding), `backend_python/` (API Flask locale), `js_web/` (modules JS propres), `github_repo/` (README et .gitignore).
- Aucune reference a Render dans les nouvelles sources ; backend local par defaut `http://127.0.0.1:5001`.
- Depot GitHub dedie cree et verifie dans Microsoft Edge : `The-Golden-Beast-API` (Public, description avec lien retour profil/site). Aucun autre depot touche, aucun push effectue.
- `flutter analyze` : No issues found (exit 0).
- `flutter build apk --release` : succes, APK `TheGoldenBeast-Flutter-v2.3.0-b111.apk`, 45540685 octets, SHA-256 `400f63fc9b284bf932c3239d7b4fdb7b040b57e48eeadc77851b153c8f144a3e`.
- Correctifs appliques : embedding v2 (`flutterEmbedding=2`), update_service dart (`response.stream`, `Uri.file`), http.dart nettoye, assets/.gitkeep, analysis_options.yaml, widget_test.dart, regeneration Android v2.
- Verifications locales : py_compile OK, node --check 4/4, pytest 71/71, npm run check RESULTAT SAIN (255 regles MD), robocopy /MIR sauvegarde mise a jour.

## 43. Version correctrice No-Render The Golden Beast - 29 novembre 2026
- Abandon definitif de Render : plus aucun appel onrender.com dans app.js, version.json, MainActivity.java, online_app.py, boot_check.py ni les pages d installation (29/11/2026).
- Distribution exclusivement via GitHub Releases API (manifest + asset APK) avec repli RAW.
- Version 2.3.1 / build 112, notice 2026-11-29-v2.3.1-b112, APK TheGoldenBeast-v2.3.1-b112.apk.
- SHA-256 : 941b1a86e092f0a9436fbb5ad14c6ed923fa0b8faadadb9899eee599e9995ade.
- Release v2.3.1-b112 publiee ; asset APK non attache via CDP ( limite du navigateur ), a ajouter manuellement dans Edge.
- npm run check : RESULTAT SAIN, 256 regles MD, 71 pytest.

## 29 novembre 2026 - Centralisation du dossier unique et suggestions retenues

Nouvelle organisation : tout le travail passe par `C:\Users\youssef\Desktop\dossier complet github`.
Cinq blocs restructurÃ©s : `00_PILOTAGE` (sources de verite), `01_THE_GOLDEN_CLEAN`
(v5.9.0 PC / 3.18.0+23 Android), `02_THE_GOLDEN_BEAST/source` (2.3.1/b112),
`03_SITE_GITHUB` (ex-GITHUB CONFIG), `OUTILS/flutter_sdk` ; elements obsolescent
isoles dans `_ARCHIVE` (snapshot 2.2.24/b109, Capacitor v1.0, brouillon 166 Mo).
Aucune suppression effectuee. Chemins absolus propages dans 34 fichiers textes.
PAT GitHub retire du remote de `deploy_ready` (rotation a faire cote GitHub).
`npm run generate` puis `npm run check` : code de sortie 0, 71 pytest, regles 257 uniques.
Suggestions professionnelles retenues (selection multiple, 8/8) : securite PAT/secrets,
organisation GitHub, SEO du site, accessibilite, performance/artefacts, coherence
identitaire, amelioration native, analyse reguliere. Details dans `SUGGESTIONS_PROFESSIONNELLES.md`.
Prochaine etape : validation de la liste de purge des artefacts regenerables.
## CORRECTIF 29 novembre 2026 - suppression totale de Render

Les URLs `the-black-beast.onrender.com` mentionnees ci-dessus sont historiques et
ne doivent plus etre utilisees. The Golden Beast 2.3.2 (build 113) est une
application native autonome : l'interface est embarquee dans l'APK, la mise a
jour est verifiee sur les GitHub Releases avec verification SHA-256, et le
site de reference est https://yousseftuto14.github.io/the-golden-beast.html .
Aucun serveur externe n'est requis au demarrage ni pour les mises a jour.
## 29 novembre 2026 - The Golden Beast 2.3.2/b113 : APK natif, SHA-256, fin de Render

Diagnostic : maintenance.json a true, Render en HTTP 503, release v2.3.1-b112 sans asset APK (repli 404).
Corrections : maintenance false, Render supprime totalement (code, pages, docs, boot_check local),
fetchVersionManifest exige un asset .apk, downloadUpdate/installUpdate verifient taille et SHA-256.
Version 2.3.2 / build 113, tag v2.3.2-b113, APK 38 791 760 octets, SHA-256
54639369b3846c06f2e6f04eb3ca83c8688f8c6e4ae741e994ae48bf9cbfa328, signe avec blackbeast-release.jks.
Build Gradle 8.9 / JDK 17 / SDK 35 reussi en 27s. npm run generate OK, npm run check code 0
(71 pytest, 54 fichiers lint, 257 regles, RESULTAT: SAIN). Commit local deploy_ready f54f5ba, sans push.
Site : VERSIONS_CENTRALES.json est la source unique lue par build-site-v2.mjs et build-readme.mjs ;
pages -v2, README profil, beast-readme.md et pages v1 corrigees, apercu verifie.
Publication GitHub Releases et pages site pretes : en attente du jeton GitHub (jamais stocke) ou d'une
session Edge authentifiee port 9223. Les versions v2.2.22-b107 et v2.2.23-b108 sont conservees.
Suggestions professionnelles 8/8 reconduites et detaillees dans SUGGESTIONS_PROFESSIONNELLES.md.
## 29 novembre 2026 - Publication reelle The Golden Beast 2.3.2-b113 et site synchronise

Release GitHub v2.3.2-b113 publiee via session Edge authentifiee (CDP 9223) : asset
TheGoldenBeast-v2.3.2-b113.apk, 38 791 760 octets, sha256 54639369b3846c06f2e6f04eb3ca83c8688f8c6e4ae741e994ae48bf9cbfa328
(verifie par API GitHub : digest distant identique). Versions b107 et b108 conservees.
README du depot the-black-beast cree ; README du profil YoussefTuto14 et 11 pages de
yousseftuto14.github.io commitees depuis VERSIONS_CENTRALES.json (pages invariantes verifiees SAME).
Rendu live verifie : 5.9.0 / 3.18.0 / 2.3.2-b113, lien APK direct, pas de Render ni de maintenance.
Audit Lighthouse sur la page d accueil : accessibilite 1, bonnes pratiques 1, SEO 1, aucun echec.
Purge journalisee effectuee : 5 061 fichiers, 1 549 483 624 octets, JOURNAL_PURGE.csv.
Signature GPG non publiee : aucune cle privee fournie (pas de .asc invente). Rotation du PAT a faire par Youssef.
## 29 novembre 2026 - Mise a jour directe dans la section A propos (The Golden Beast 2.3.3-b114)

Demande : le bouton Verifier les mises a jour doit comparer en temps reel la version installee
(fournie par AndroidBridge) a la derniere release GitHub, afficher clairement "A jour" ou
"Nouvelle version disponible", et proposer en bas de section deux options distinctes :
Option 1 installation en direct avec progression 0-100 % puis installation native avec gestion
des sources inconnues ; Option 2 telechargement sur GitHub.

Cause de la redirection vers le site : startNativeUpdate() avait un repli systematique
openExternalUrl(githubReleasesUrl()) sur TOUS les chemins d'erreur (fetch, asset absent,
downloadStatus -1, timeout, installUpdate). checkVersion() ecrasait en plus state.config.version
avec la version distante, ce qui rendait les libelles "a jour / nouvelle version" faux.
La permission ACTION_MANAGE_UNKNOWN_APP_SOURCES n'etait pas demandee cote Java.

Corrections : state.installedVersion/installedBuild separes de la version distante,
fetchVersionManifest() renvoie tag/releaseUrl, checkVersion() compare a la version installee,
refreshAboutUpdateStatus() affiche le statut et montre le bloc de deux options,
startDirectUpdate() ne redirige plus jamais vers le site sur erreur, getConfig() renvoie build,
ensureUnknownSources() + canRequestPackageInstalls() dans MainActivity.java, verification
taille + SHA-256 conservee. Version 2.3.3 / build 114 partout.

APK signe : TheGoldenBeast-v2.3.3-b114.apk, 38 793 030 octets, sha256
123fc9cc8c72a06d876cc8285e36a139c0147feaf7fe13b44dd0f8594ec050f0. Release v2.3.3-b114
publiee via Edge CDP 9223 avec asset verifie (digest distant conforme) ; b107, b108 et b113
conserves. 15+1 fichiers sources pousses via cdp6.mjs replacefile2 (version.json, index.html,
app.css, app.js, data.js, MainActivity.java, build.gradle, README.md du depot...), verification
distale : version.json 2.3.3/114, maintenanceMessage vide, aucun onrender.com.
README du profil YoussefTuto14 et pages github.io synchronises depuis VERSIONS_CENTRALES.json
(21 pages comparees au distant, 11 deja identiques). npm run generate OK puis npm run check
code 0 : 71 pytest, lint 54 fichiers, 257 regles MD, RESULTAT SAIN.
Signature GPG toujours en attente d'une cle privee ; rotation du PAT a faire par Youssef.
## 29 novembre 2026 - Suggestions professionnelles retenues (mise a jour directe A propos)

SÃ©lection multiple de Youssef apres la livraison de The Golden Beast 2.3.3-b114 :
- [x] Test Android rÃ©el (Ã  faire par Youssef : installer l'APK v2.3.3-b114, vÃ©rifier l'absence de bandeau de maintenance, tester les deux options de mise Ã  jour depuis Ã€ propos).
- [x] Signature GPG de l'APK Beast (en attente d'une clÃ© privÃ©e fournie par Youssef ; aucune signature inventÃ©e).
- [x] ContrÃ´le rÃ©gulier automatique (dÃ©jÃ  actif : automation every 7 jours, npm run check, prochaine exÃ©cution 06/12/2026).
- [x] Audit SEO/accessibilitÃ© (dÃ©jÃ  terminÃ© : Lighthouse site live accessibilitÃ© 1 / bonnes pratiques 1 / SEO 1, aucun Ã©chec).
- [ ] Rotation du PAT (non retenue dans cette sÃ©lection ; Ã  faire par Youssef sur GitHub si souhaitÃ©).

Ces Ã©tats sont consignÃ©s sans rÃ©Ã©criture de l'historique (append-only).

## 29 novembre 2026 - Deploiement complet The Golden Beast 2.3.4-b115 (option 2 via github.io)

Demande de Youssef : deploiement immediate, deux choix clairs pour la mise a jour depuis le telephone, chaine fiable apres chaque deploiement.

- Version 2.3.4 / build 115, tag v2.3.4-b115. APK local signe : TheGoldenBeast-v2.3.4-b115.apk, 38 793 161 octets, sha256 6ac06fe9581020b67edc008435ab921d078ef4041e5d9ef391116d2c1885eeae.
- Option 1 Installation en direct : telechargement APK dans l'application avec progression 0-100 %, verification taille + SHA-256 native, permission sources inconnues demandee puis installUpdate(). Aucun repli automatique vers le site sur erreur.
- Option 2 Via mon site github.io : siteDownloadsUrl() ouvre https://yousseftuto14.github.io/golden-beast-downloads.html ; cette page contient le lien APK direct et le lien GitHub.
- checkVersion() compare la version installee (natif) a la derniere release GitHub : affiche "A jour" ou "Nouvelle version disponible : vX-bN".
- Release GitHub v2.3.4-b115 publiee avec asset APK (digest distant conforme). Les versions b107, b108 et b114 restent conservees.
- Source GitHub poussee et verifiee identique au local ; site github.io publie (9 pages modifiees) et verifie identique au local ; README du profil et README du depot Beast a jour.
- npm run generate puis npm run check : code 0 (71 pytest, lint 54 fichiers, 257 regles MD, RESULTAT SAIN).
- verifier-chaine.ps1 : VERIFIER_CHAINE_OK (controles distants en WARN uniquement a cause du quota de l'API GitHub publique, deja verifies separement).
- Consignation append-only. Aucune suppression de fichiers.

## 29 novembre 2026 - Derniere partie : onglets uniques, suggestions et chaine fiable

Demande de Youssef : un seul onglet de navigateur par defaut, suggestions avec cases a cocher [ ], application de la derniere liste de suggestions et arret ensuite.

- Un seul onglet Edge/CDP utilise pour les operations GitHub : cdp6.mjs navigue dans l'onglet existant (replacefile2/createfile2). Un second onglet n'est ouvert que si une verification doit rester visible pendant une edition, avec explication prealable.
- Test automatique anti-regression ajoute dans tests/test_online.py : test_native_direct_update_never_falls_back_to_site verifie qu'aucun repli site n'existe dans startDirectUpdate() cote natif, que les quatre boutons GitHub passent par siteDownloadsUrl() et que les permissions sources inconnues sont demandees cote Java.
- Controle hebdomadaire etendu : controle_hebdo.ps1 enchaine npm run check, verifier-chaine.ps1, les pages live github.io (downloads, cv, the-golden-beast), la page release live et un HEAD sur l'asset APK. Rapport append-only dans RAPPORT_CONTROLE_HEBDO.md. Nouvelle automation active aut_2280584e0001DesD8RaeAu80Gs, every 7 days, prochaine execution 06/12/2026.
- Guide de publication CDP cree : 00_PILOTAGE/GUIDE_PUBLICATION_CDP.md (onglet unique, manifeste, build, site, release asset, push source et pages, verifications, depannage).
- Verification finale des 3 applications consignee dans 00_PILOTAGE/VERIFICATION_FINALE_3_APPS.md : Beast 2.3.4/b115, Golden Clean Android 3.18.0, Nettoyeur PC 5.9.0, sources distales conformes et aucune dependance serveur.
- Controle reel : CONTROLE_HEBDO_OK, verifier-chaine OK, 72 pytest, npm run check code 0.

Cette section est ajoutee sans reecriture de l'historique (append-only).

## 29 novembre 2026 - Correction pont natif et deploiement 2.3.5-b116

Demande de Youssef : erreur "Value undefined of type java.lang.String cannot be converted to JSONObject" lors de l'installation directe, decalage de version affichee (v2.3.3 en haut, 2.3.4 a l'accueil), et chaine de mise a jour fiable pour les membres.

Cause identifiee : native() dans mobile/www/js/app.js passait des objets JavaScript a AndroidBridge.call(String, String). Le WebView les convertissait en "undefined" ; new JSONObject("undefined") cote MainActivity.java levait une exception, renvoyait {"error": ...} et startDirectUpdate() abandonnait. Le badge haut affichait la version native installee tandis que l'accueil affichait la release distante ; checkVersion() passait "changed" au lieu de "newer" a showUpdateNotice(), d'ou le message incoherent "aucune mise a jour possible".

Corrections appliquees :
- native() serialise systematiquement le payload avec JSON.stringify ; MainActivity.java rejette defensivement null, vide, "undefined" et "[object Object]".
- renderInstalledVersion() unique : version installee (natif) et derniere release (GitHub) sont distinctes et affichees ensemble ; repli manifeste via raw.githubusercontent.com si l'API GitHub renvoie 403.
- Option 1 : installation directe dans l'application avec progression 0-100 % et verification taille + SHA-256 ; option 2 : passage par yousseftuto14.github.io puis GitHub, sans repli site sur les chemins d'erreur de l'option 1.
- Version 2.3.5 / build 116 centralisee dans VERSIONS_CENTRALES.json, version.json, app.js, data.js, build.gradle et notice_id.json.
- APK signe : TheGoldenBeast-v2.3.5-b116.apk, 38 793 792 octets, SHA-256 e2e9003d03211274cf979b939e87a8d52a3ad547def5cdced806f705f3c505fa.
- Release GitHub v2.3.5-b116 publiee avec asset verifie ; b107, b108, b114 et b115 conserves.
- Site github.io : pages guide-publication.html (guide + checklist avant publication) et rapport-deploiement.html (rapport dans "A propos") generees et liees ; controle automatique passe de hebdomadaire a quotidien (aut_2281387c00011kwfTrOpG5ajzE).
- npm run generate puis npm run check : code 0 (72 pytest, RESULTAT SAIN).

En attente externe : rotation du PAT par Youssef, fourniture d'une cle privee GPG pour le .asc (aucune signature inventee), test Android reel par Youssef. Aucun PAT affiche ni stocke. Historique append-only respecte.

## 29 novembre 2026 - Audit global et deploiement 2.3.6-b117

Demande de Youssef : analyse complete et approfondie du site, du profil GitHub, de The Golden Beast et des autres applications, puis application des suggestions validees, sans modification avant validation.

Constat principal : ReferenceError dans mobile/www/js/app.js (esc(installed) sans variable declaree) avalee par checkVersion(), ce qui empechait refreshAboutUpdateStatus() et le bouton "Verifier les mises a jour". L'application live github.io/beast/ etait encore en 2.3.1/b112 avec message de maintenance. Le flux RSS etait en 5.9.0/3.14.0, le changelog et les telechargements omtaient b113/b114/b115, la description du depot changelog annoncait encore 2.2.23, le topic flask etait present sur the-black-beast et le depot The-Golden-Beast-API etait vide.

Corrections appliquees :
- app.js corrige : esc(state.installedVersion || state.config.version || '') ; state 2.3.6/117 ; aucun repli site sur l'option 1.
- Versions centralisees dans VERSIONS_CENTRALES.json avec historique_installables [b116,b115,b114,b113,b108,b107] et versions_sans_apk.
- APK signe : TheGoldenBeast-v2.3.6-b117.apk, 38 793 924 octets, SHA-256 f797d8ca1e2583b5bc86d53a9cf45e06fe21f4672c29dc6329be818055d56f08.
- Release GitHub v2.3.6-b117 publiee avec asset verifie (digest conforme), b107/b108/b113/b114/b115/b116 conserves.
- Site github.io : feed.xml, sitemap.xml, changelog.html, golden-beast-downloads.html, the-golden-beast.html, cv.html, roadmap.html, guides.html, comparateur.html, guide-statut.html, README profil, guide-publication.html et rapport-deploiement.html synchronises ; github.io/beast/index.html remplace par une redirection et beast/version.json mis a 2.3.6/b117 sans maintenance.
- Pages v1 locales archivees dans 00_PILOTAGE/_ARCHIVE_V1/ et remplacees par des stubs non publicables.
- Depots GitHub : description du depot changelog mise a jour, topic flask retire de the-black-beast, README du depot historique The-Golden-Beast-API ajoute et description corrigee.
- npm run generate puis npm run check : code 0 (72 pytest, RESULTAT SAIN). verifier-chaine.ps1 : VERIFIER_CHAINE_OK.

En attente externe : rotation du PAT par Youssef, fourniture d'une cle privee GPG pour le .asc (aucune signature inventee), test Android reel par Youssef. Aucun PAT affiche ni stocke. Historique append-only respecte.


## REGLE 258 ET CHOIX UTILISATEUR — 2026-11-29

- Regle capitale 258 ajoutee : les suggestions professionnelles en fin de tache doivent etre presentees via un formulaire interactif reellement cochable (`question`, `multiple: true`), jamais avec des cases Markdown `[ ]` non cliquables. L'utilisateur coche lui-meme ; aucune suggestion n'est imposee ni pre-cochee. Les choix retenus sont consignes en append-only dans les 6 documents de suivi et les 2 `data/agent_suivi.json`.
- Choix retenus par Youssef le 2026-11-29 : Surveiller github.io/beast/ ; Cle privee GPG ; Rotation du PAT ; Patch GPG/rotation non prioritaires ; Test Android reel b117.
- Surveillance appliquee : `00_PILOTAGE/outils/controle_hebdo.ps1` verifie desormais `beast/version.json` (version, build, maintenance false, SHA-256) et `beast/index.html` (redirection vers golden-beast-downloads.html et identite The Golden Beast). L'automation quotidienne deja active (`aut_2281387c00011kwfTrOpG5ajzE`) utilise ce script : aucune recreation necessaire.
- Cle GPG et rotation du PAT : actions externes a Youssef, enregistrees comme non prioritaires ; aucun jeton ni cle n'est affiche, stocke ou invente par l'agent.
- Test Android reel b117 : a effectuer par Youssef sur le telephone.
- Site : regle 258 ajoutee au guide de publication et au README de profil (`build-site-v2.mjs`, `build-readme.mjs`); pages correspondantes a regenerer et publier.
- Validation : `npm run generate` puis `npm run check` (code 0 obligatoire), version 2.3.6/build 117 inchangee, aucun APK modifie, aucune suppression.
# DOCUMENTATION_SUIVI_AGENT.md — The Golden Beast / The Black Beast

Date de référence : **2026-11-27**
Version courante du projet : **2.3.0** (build **111**, versionCode **111**, synchronisé depuis `version.json`)
Source de vérité : `C:\Users\youssef\Desktop\dossier complet github\02_THE_GOLDEN_BEAST\source`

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
robocopy "C:\Users\youssef\Desktop\dossier complet github\02_THE_GOLDEN_BEAST\source" "C:\Users\youssef\Desktop\The Black Beast - SAUVEGARDE" /MIR
robocopy "C:\Users\youssef\Desktop\dossier complet github\02_THE_GOLDEN_BEAST\source" "C:\Users\youssef\Desktop\The Black Beast - SAUVEGARDE" /L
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


## 19. Règles 127 à 133 — recherche web, audio local, mises à jour propres et decks continus (27 novembre 2026)

- Règles **127-133** ajoutées après la règle 126 dans `DOCUMENTATION_TOTALE.md` : recherche web ciblée avant modification et efficacité ; musique embarquée dans les assets/APK sans 4G répétée ; génération illimitée de decks par lots de 5 ; deck en cours Évolution/Héros avec proposition immédiate ; message de mise à jour soigné ; flux direct affiché dès l'audit à 0 % avec barre de pourcentage ; notification de mise à jour insistante et mise à jour automatique en un clic.
- Recherche web ciblée effectuée : page officielle Supercell Clash Royale consultée (jeu de cartes, Évolutions) et documentation Android officielle sur `assets/` / `res/raw/` confirmant l'embarquement local des ressources. Les détails chiffrés de composition du deck n'ont pas pu être extraits des sources ouvertes ; les contraintes fournies par Youssef sont appliquées sans invention de règle.
- Audio : `mobile/www/audio/golden-beast-ambient.weba` reste la source unique, déjà incluse dans l'APK via `assets.srcDirs = ['../../www']`. `scripts/build.py` vérifie désormais la présence du fichier et la configuration Android. Note ajoutée dans `mobile/android/architecture/LOCAL_AUDIO.md` et liée depuis le README d'architecture.
- Mise à jour : panneau redessiné (titre lisible, message court, bouton « Mettre à jour », fermeture par bouton/Échap), plus de détails techniques exposés. Le bouton unique déclenche soit le téléchargement/installation natif, soit un vidage du cache local et un seul rechargement web avec garde anti-boucle (`cr_update_applied_once`).
- Decks : `#deck-limits` n'affiche plus « Spéciaux », seulement « Évolution » et « Héros », chacun cliquable pour proposer cinq decks complets autour de la carte sélectionnée en utilisant toutes les cartes. La génération « tout simplement » ajoute désormais des lots illimités de 5 decks avec rotation du pool, signatures vues et bouton de réinitialisation.
- Flux direct : `travail_live.json` mis à jour dès l'audit initial à 0 %, puis à chaque étape ; `travail.html` et le flux latéral affichent les pourcentages en bas de chaque étape. La boîte reste visible jusqu'au retrait manuel (règle 126).
- Tous les changements sont strictement locaux : aucun push, Render, APK final, publication ni resynchronisation `deploy_ready`.


## 20. Flux direct fiable et selection souris developpeur (28 novembre 2026)

- Regle 134 ajoutee apres la regle 133 dans `DOCUMENTATION_TOTALE.md`.
- Flux direct fiabilise : actualisation toutes les 1,5 s avec horodatage, garde anti-chevauchement, anti-sonde toutes les 2 s et relance automatique si une mise a jour a ete manquee. La boite reste visible jusqu'au retrait manuel par le developpeur; le contenu est vide entre deux commandes et se remplit des la commande suivante.
- Outil developpeur `Selection souris` : bouton reserve au developpeur dans le panneau, tracé d'un rectangle style Windows (bleu translucide + bordure nette), coordonnees `pageX/pageY`, `clientX/clientY`, largeur/hauteur, scroll, taille de la fenetre et du document, et elements/selecteurs présents dans la zone.
- Coordonnees page calculees explicitement depuis `clientX/clientY + scrollX/scrollY` pour rester exactes apres defilement; resultat affiche, copiable et enregistre dans `cr_rect_selection`.
- Sortie garantie par Echap, bouton fermer, bascule du bouton ou fermeture du panneau developpeur; la géométrie des elements fixes et l'utilisation normale du site restent inchangées.
- Boucle locale verifiee : `npm run check`, `npm run verify`, tests Python, `node --check`, navigateur sans erreur console et capture d'ecran du tracé.

## 21 — Sept lots consecutifs, confort et outils developpeurs (28 novembre 2026)

- Regle 135 ajoutee apres la regle 134 : execution locale continue des sept lots, recherche web ciblee avant modification, flux direct fiable des la seconde 0 sans gel ni fermeture prematuree, et une seule sauvegarde miroir finale.
- Recherche web : MDN prefers-color-scheme et prefers-reduced-motion, Android Play Core (mises a jour flexible/immediate), page officielle Supercell Clash Royale. Les regles numeriques exactes du jeu n'ont pas ete inventees.
- Lots 2 a 6 implementes dans le front local : themes royale-dark/light/golden, recherche universelle, accessibilite, icone audio discrete et mute rapide, outils decks (archetype, remplacement de case, diagnostic, comparateur, favoris, historique, notes), fiches d'arenes locales, simulateur de points, antidote local et AMR, badge de mise a jour et apercu membre.
- Nouveaux modules locaux : js/gb-core.js, js/gb-decks.js, js/gb-arena.js, js/gb-dev.js et android/architecture/FLUTTER_BRIDGE.md.
- Bug corrig pendant la verification : goTo() passait une fonction a reveal() sans l'executer, provoquant une TypeError ; correction dans gb-core.js. Les outils de deck apparaissent apres le rendu asynchrone et ont ete verifies apres attente.
- Verification navigateur : recherche 'arch' renvoie cartes, evolutions, heros, champions, decks conseilles et outils ; generation de 5 decks avec filtre cycle ; remplacement et retrait de case avec surlignage efface ; comparateur, note, favori, historique, simulateur, test de notification et verification d'assets sans erreur console.
- Aucun deploiement : ni git push, ni Render, ni compilation/signature APK, ni publication, ni resynchronisation deploy_ready.


## 22. Application locale des idées 161-330 (22 novembre 2026)
- Règle 136 ajoutée après la 135 : exécution continue des 170 idées sans doublon, flux direct actif dès la seconde 0, refonte Constructeur / Sélection cartes, temps réel avec départ et IP développeur uniquement, et une seule sauvegarde miroir finale.
- Modules locaux ajoutés : gb-builder-advanced, gb-presence-advanced, gb-member-advanced, gb-dev-advanced (JS/CSS), plus endpoints développeur /api/online/dev/state, /log, /cleanup et FLUTTER_READINESS.md.
- Bugs corrigés : paintInfo absent, contrat /api/online/dev (users au lieu de members), boucle MutationObserver, racine constructeur détachée, ordre des arguments qs/qsa, helper qs remplacé par document.querySelector dans isDecksActive.
- Contrôles locaux : node --check, py_compile, pytest verts, npm run check / verify RESULTAT: SAIN, 2.2.16/build 101, aucune géométrie fixe modifiée.
- Aucun déploiement : pas de git push, Render, APK externe, publication ni resynchronisation deploy_ready.


## 23. Cycle local 36-52 — 220 idées RoyaleAPI (431-650)

- Règle 137 ajoutée après la 136 : applications des idées 431-650 sans doublon, données de démonstration localement étiquetées, aucune statistique officielle inventée,entrées/sorties garanties, flux direct de 0 % à OK, contrôles puis une seule sauvegarde miroir.
- Cinq nouveaux modules locaux ajoutés : gb-meta-explorer, gb-profile-clan, gb-war-arena-events, gb-generator-social, gb-finishing-advanced (JS + CSS ES5 scopés, drapeaux de chargement).
- Vérifications : node --check sur 10 modules JS, py_compile, 71 pytest verts, npm run check puis npm run verify → RESULTAT: SAIN, version locale/Render 2.2.16/101, notice identique, 136 règles MD uniques, identité OK.
- Incident local : le serveur Flask de fond a été interrompu par timeout (SIGTERM) pendant la vérification ; il a été relancé puis npm run check est repassé au vert. Aucun déploiement effectué.


## 24 — Séquence ordonnée T01-T18, corrections UI et audit Flutter local (28 novembre 2026)

T01-T18 ont été exécutés dans l'ordre strict, uniquement en local. Le flux direct a été actif dès la seconde 0 avec progression continue jusqu'à `OK`, sans fermeture prématurée ni défilement horizontal. La règle 139 a été ajoutée après la 138.

Corrections UI : les lanceurs flottants (Membre, Méta local, Finitions & qualité, Guerre/Arènes, Profils & Clans, Générateur social) sont regroupés dans un dock unique encadré (`gb-launcher-dock.css`, `gb-launcher-dock.js`) avec entrée/sortie fiables (bouton, clic extérieur, Échap). La barre d'en-tête (audio, recherche, préférences, mode développeur, flux direct) a été replacée au-dessus de l'identité protégée : `meta-right` se termine à y=30 et la marque commence à y=34 ; la géométrie du `topbar` reste 780×117.

Vérifications fonctionnelles : atelier Decks (Constructeur et Sélection cartes) ouvert/fermé proprement, temps réel et console développeur sans régression, audio local `audio/golden-beast-ambient.weba` en boucle, 0 erreur console, 0 débordement horizontal, 10 drapeaux de readiness vrais.

Audit Flutter/Android Studio local : Flutter, Dart et Java absents du PATH ; Android Studio installé mais SDK/JDK non exposés ; aucun `gradlew.bat` ; `versionCode 101` / `versionName 2.2.16` cohérents. Les notes sont dans `mobile/android/architecture/FLUTTER_READINESS.md`. Aucune installation, compilation, signature ni publication n'a été effectuée.

Contrôles : `node --check` sur 13 fichiers JS, `py_compile`, 71 pytest verts, `npm run check` et `npm run verify` → RESULTAT: SAIN (version locale/Render 2.2.16/build 101, noticeId identique, `deploy_ready` propre, sauvegarde OK, 138 règles MD uniques, identité OK). Une seule sauvegarde miroir `robocopy /MIR` a été effectuée après vérification. Aucun `git push`, déploiement Render, APK externe ni publication.

## 25. Regle 140 — anti-decalage et parametres valides
- Regle 140 ajoutee apres 139 : aucun nouvel element ne doit decaler l'interface ou modifier les reglages deja valides par Youssef.
- Zones protegees isolees avec `isolation:isolate` via `mobile/www/css/gb-zone-guard.css` : marque/couronne, en-tete, dock, navigation, RS Professionnel et flux developpeur.
- `contain` deliberation evite sur les elements fixes afin de ne pas creer de bloc contenant et ne pas deplacer la geometrie validee.
- Verification non destructive : rectangle identique avant/apres, preferences inchangees (`cr_theme=golden`, `cr_font_scale=90`, `cr_contrast=high`, `cr_reduce_motion=on`, `cr_sound_prefs` volume 0.44), 0 erreur console, 0 debordement horizontal.
- Controles locaux : `node --check` sur 13 fichiers JS, `py_compile`, 71 tests verts, `npm run check` + `npm run verify` RESULTAT: SAIN, 139 regles MD uniques.
- Aucun deploiement : ni git push, ni Render, ni APK/iOS final, ni publication.


## 26. Regle 141 - suppression des ateliers flottants et integration des vues
- Regle 141 ajoutee apres la regle 140 : retrait de la boite flottante « Ateliers Locaux » et des boutons flottants parasitaires de l'interface publique.
- `mobile/www/css/gb-ui-integration.css` et `mobile/www/js/gb-ui-integration.js` crees et lies dans `mobile/www/index.html` apres les fichiers de garde-fou.
- Les outils sont integres dans les vues dediees : Analyse/Meta, Decks, Arenes, En ligne, avec une barre technique reserveee au mode developpeur.
- Les regles 1 et 2 sont preservees : flux direct actif des la seconde 0, 7 etapes a 100 %, zero decalage des zones protegees et parametres valides inchangees.
- Verification navigateur : dock et lanceurs flottants caches 0x0, 5 barres integrees et 11 boutons, rectangle identique, 0 erreur console, 0 debordement horizontal.
- Controles : `node --check` sur 14 fichiers JS, `py_compile`, 71 pytest verts, `npm run check` + `npm run verify` RESULTAT: SAIN, 140 regles MD uniques.
- Aucun deploiement : ni git push, ni Render, ni APK/iOS final, ni publication, ni resynchronisation deploy_ready.


## 27. Regle 142 — audit retrospectif, finder Tournois, Selection cartes et zone basse

- Regle 142 ajoutee immediatement apres la regle 141 avant `## SOMMAIRE` dans `DOCUMENTATION_TOTALE.md` (haut numero 142, 141 regles uniques retenues par le controle qualite car la regle 88 est historiquement absente).
- Audit source : le finder Tournois existait dans `mobile/www/index.html` (lignes 742-754 : `#finder-tabs`, `#finder-panel`, `#btn-finder-refresh`, `#finder-list`) mais etait masque par `app.js` pour les niveaux < 5 ; la logique `loadFinder()` restait presente. Le detecteur Collision etait un bouton public du constructeur ; les libelles `Activite` etaient disperses dans les modules presence/finitions.
- Restauration locale : `mobile/www/css/gb-restore-finder.css` et `mobile/www/js/gb-restore-finder.js` crees puis lies apres `gb-ui-integration.css` / `gb-ui-integration.js`. Le finder est force visible pour tous (`body.finder-restored`), avec 4 decks clairement etiquetes `demonstration locale`, 8 cartes alignees, elixir moyen, archetype francais, liens copier/ouvrir `https://link.clashroyale.com/deck/fr?deck=...`, aucun chiffre officiel invente.
- `Selection cartes` est desormais un bloc riche et interactif dans Decks (`#gb-restore-selection`) : 36 cartes selectionnables, filtres cout 0-9+, Evolution/Heros/Sorts, images locales, ajout en un clic. Le detecteur Collision est uniquement dans le panneau developpeur (`#gb-restore-collision`) ; le bouton public est masque. `RS Professionnel` reste fixe et devient cliquable pour revenir a l'accueil. Les libelles parasites `Activite` sont masques.
- Regle 1 respectee : flux direct actif des la seconde 0, barre de pourcentage continue, aucun gel, aucun defilement horizontal, aucune fermeture avant `OK`. Regle 2 respectee : themes/contraste/taille de police/audio/jeton developpeur preservés, zones protegees inchangees (topbar 780x117, nom/couronne x293 y34, meta-right fin y30, nav basse x195 y773, rs-pro x10 y719, flux x426 y108), 0 erreur console, 0 debordement horizontal.
- Verifications : `node --check` sur tous les JS, `py_compile` sur backend/scripts, `npm run check` exit 0 (71 pytest verts), `postcheck` → `npm run verify` RESULTAT SAIN, version locale/Render 2.2.16/build 101, noticeId identique, deploy_ready propre, sauvegarde OK, 141 regles MD uniques, identite OK. Aeronef non compile, aucun deploiement.


## 28. Regle 143 — audit complet et son de fin local

- Regle 143 ajoutee apres la regle 142, avant `## SOMMAIRE` dans `DOCUMENTATION_TOTALE.md`.
- Audit source vs `C:\Users\youssef\Desktop\The Black Beast - SAUVEGARDE` : `SRC_ONLY 0`, `BAK_ONLY 0` ; 15 fichiers `.pyc` generes sous `build\*\localpycs` laisses en place, aucune suppression risquee.
- Tri : retraits volontaires documentes (dock flottant -> outils integres, musique generative -> piste locale, doublon `.webm` supprime) ; element essentiel perdu = son de fin de mise a jour uniquement genere par Web Audio.
- Restauration : `mobile/www/audio/update-complete.wav` (37 528 octets, 22050 Hz mono 16 bits, ~0,85 s) embarque localement, aucun reseau/4G.
- `mobile/www/js/sounds.js` : `END_TRACK`, `endAudio`, `playUpdateEnd()` avec volume `volume*0.75` et `.play()` capture ; `updateDone()` prefere le fichier local quand `sfxOn`, sinon repli Web Audio. `safeVibrate()` protege `navigator.vibrate` par `userActivation`.
- `scripts/build.py` valide les deux fichiers audio locaux ; `mobile/android/architecture/LOCAL_AUDIO.md` documente la piste d'ambiance et le son de fin.
- Regles 1/2 respectees : flux direct des la seconde 0, zero decalage, paramètres valides et zones protegees inchanges (`cr_theme=light`, `cr_font_scale=90`, `cr_contrast=high`, `cr_reduce_motion=on`, volume 0.44).
- Verifications : `node --check` sur tous les JS, `py_compile`, 71 pytest verts, `npm run check` / `npm run verify` RESULTAT: SAIN, version locale/Render 2.2.16/build 101, 142 regles MD uniques, navigateur 0 erreur console et 0 debordement horizontal.
- Deploiement : aucun. Aucun git push, Render, build APK/iOS final ou publication ; aucune resynchronisation `deploy_ready`.


## 29. Regle 144 — Refonte structurée du Mode Constructeur

- Regle 144 ajoutee immediatement apres la regle 143 et avant `## SOMMAIRE` dans `DOCUMENTATION_TOTALE.md`.
- `mobile/www/js/gb-builder-advanced.js` : `renderBuild()` restructure le panneau en trois blocs de meme niveau — `Composition & Roles`, `Compteurs & Equilibre`, `Variantes & Echange` — avec titres, marges, alignement et lisibilite soignes. La barre d'actions dupliquee (Conserver / Annuler / Copier en double) a ete supprimee ; une seule barre de pied reste (`preview-toggle`, `copy-deck`, `clear-ask`, `keep`, `cancel`). Tous les gestionnaires `data-act` et `data-ctl` sont preserves.
- `mobile/www/css/gb-builder-advanced.css` : grille locale `repeat(auto-fit, minmax(230px,1fr))`, `gap:10px`, `align-items:start`, `isolation:isolate`, cartons cadre bleu marine/or, titres dores centres, gardes `max-width`/`overflow`, `.gb-adv-actions-inline { display:none !important; }`, colonne unique sous 480px. Aucune modification des zones critiques ni de la geometrie fixe.
- Verification navigateur : 3 blocs de largeur egale, empiles sur viewport etroit, 0 debordement horizontal, 0 erreur console, preferences validees intactes (`cr_theme=light`, `cr_font_scale=90`, `cr_contrast=high`, `cr_reduce_motion=on`, volume audio 0.44), zones protegees inchangees.
- Controles locaux : `node --check` sur JS, `py_compile`, 71 pytest verts, `npm run check` exit 0, `npm run verify` RESULTAT SAIN, version locale/Render 2.2.16/build 101, 143 regles MD uniques, identite OK.
- Aucun `git push`, Render, build APK/iOS final ou publication ; aucune resynchronisation `deploy_ready`.


## 30. Deploiement autorise v2.2.17 build 102

- Accord explicite de Youssef recu pour un cycle complet : version, notes, APK test, synchronisation, commit/push et verification Render.
- Version publiee localement : 2.2.17, build 102, versionCode Android 102, noticeId `2026-11-28-v2.2.17-b102`.
- Contenu livre : barre d'outils aerée sans fond bleu, titre et couronne degages, radar de synergie du deck a 4 axes avec suggestion locale ciblee, son de fin de mise a jour embarque sans 4G, parametres et zones critiques preservés.
- Verification locale : node --check JS, py_compile backend/scripts, 71 pytest verts, npm run check / npm run verify RESULTAT SAIN apres synchronisation Render.
- APK test compile et signe localement : `ClashIntelligence-v2.2.17-b102.apk`, 38 787 985 octets, SHA-256 `b2536ee3508552506702064f513de6d88179790cd4ff244c92f107d769c93692`.
- Une seule sauvegarde miroir `robocopy /MIR` apres verification, puis rapport final francais avec procedures de test sur telephone.
- Aucune nouvelle regle ajoutee pour ce cycle de deploiement.


## 31. Deploiement autorise v2.2.19 build 104 - panneau de mise a jour et correctif badge

- Accord explicite de Youssef pour implementer localement le panneau d'installation avec fallback propre puis publier sur tous les cotes.
- Panneau refondu : un seul bouton primary « Installer la mise a jour », fallback visible « Ouvrir le lien APK », action separee « Actualiser l'affichage », progression reelle via `downloadStatus`, timeout 90 s, aucun double rechargement.
- Correctif source : `clearUpdateBadge()` appele dans `closeUpdatePanel()` pour preservr `clearAppBadge` exige par quality_check.py ; aucune modification du fichier de controle.
- Version 2.2.19, build 104, versionCode Android 104, noticeId `2026-11-28-v2.2.19-b104`.
- APK test compile et signe : `ClashIntelligence-v2.2.19-b104.apk`, 38 788 212 octets, SHA-256 `19b24db60bb5ce1d6d975b8a84c040c141613feda43e51ce83d97915145482c0`.
- deploy_ready synchronise avec exclusions des secrets/artefacts, commit `eb7455d` pousse sur origin/main, statut final propre ; depot racine non touche.
- Verification Render : `/api/version` 2.2.19/104 avec notice correcte, `/api/live/status` synced:true, hash APK public identique au local.
- Verification locale : node --check JS, py_compile backend/scripts, 71 pytest verts, npm run check / npm run verify RESULTAT SAIN, 144 regles MD uniques, identite OK, compte a rebours robuste OK, qualite OK.
- Aucune nouvelle regle ajoutee pour ce cycle de deploiement.


## 32. Cycle GitHub v2.2.20 build 105 — option de téléchargement et catégorisation

- Version publiée localement puis sur Render : 2.2.20, build 105, noticeId `2026-11-28-v2.2.20-b105`.
- Option ajoutée dans le panneau de mise à jour : bouton `🐙 Télécharger sur GitHub` (`#up-github`) ouvrant la page des versions GitHub via le pont natif Android, puis `window.open`, puis repli `location.href`. L'état du panneau et le toast restent propres.
- APK signé : `ClashIntelligence-v2.2.20-b105.apk`, 38 788 326 octets, SHA-256 `fcbb1ccc6f6f5a016a18655927f5708041961c23e74060c97aad0dcd10f844d4`, copié dans `downloads/app.apk` et `deploy_ready/downloads/app.apk`; trois hashes identiques.
- Release GitHub `v2.2.20-b105` créée (id `461306331`) avec corps complet reconstruit à partir de `data/update_history.json` (21 161 caractères) et asset APK vérifié une seule fois, taille 38 788 326, état `starter`.
- Dépôt catégorisé : description mise à jour et topics `clash-royale`, `android`, `deck-builder`, `flask`, `mobile-app`, `the-golden-beast`.
- `deploy_ready` synchronisé avec exclusions des secrets/artifacts, commit poussé sur `origin/main`, statut final propre. Aucune URL distante ni token affiché ou modifié.
- Render vérifié : `/api/version` 2.2.20/105, `/api/live/status` synced true, hash de `/download/app.apk` identique à l'APK local (après attente de la prise en compte du push).
- Contrôles locaux : `node --check`, `py_compile`, 71 pytest verts, `npm run check` et `npm run verify` → RESULTAT: SAIN, 144 règles MD uniques, identité OK, countdown robuste, background update OK, quality OK. Avertissement DEP0190 cosmétique.
- Aucune nouvelle règle ajoutée pour ce cycle de déploiement. Aucun build iOS ni publication du dépôt racine dans cet environnement Windows.


## 33. Regle 147 — Edge prioritaire et message de mise a jour strict (v2.2.20)

- Regle 147 ajoutee apres 146 avant `## SOMMAIRE` : pour toute tache web ou connexion a un compte (YouTube, GitHub ou autre), ouvrir et utiliser le navigateur Edge personnel de Youssef, jamais le navigateur prive integre de l'agent, sans capturer ni stocker d'identifiants.
- `mobile/www/index.html` : `#up-strict` ajoute au panneau de mise a jour ; boutons About `#about-android-install`, `#about-android-github`, `#about-ios-github` ajoutes pour l'installation native ou le lien GitHub.
- `mobile/www/js/app.js` : `showUpdateCta()` affiche le message strict sur application deja installee et choisit le libelle d'action selon la presence du pont natif ; `closeUpdatePanel()` masque le message ; les boutons About declenchent soit `startNativeUpdate()` via `AndroidBridge.call(method,payload)` (`downloadUpdate` -> `downloadStatus` -> `installUpdate`), soit `openExternalUrl(githubReleasesUrl())`.
- Verification navigateur : stations et prefs proteges inchanges (topbar 740x117, nom/couronne x273 y34, meta-right x297 y4, nav basse x185 y762), `overflow=0`, 0 erreur console.
- Verifications locales : `node --check app.js`, `py_compile` backend/scripts, `npm run check` et `npm run verify` exit 0 avec RESULTAT: SAIN, 71 pytest verts, 146 regles MD uniques, version locale/Render 2.2.20/build 105, notice identique, deploy_ready propre, sauvegarde OK, identite OK, compte a rebours robuste OK, mise a jour arriere-plan OK, quality OK.
- Travail strictement local pour cette demande : aucun git push, Render, APK final, publication ni resynchronisation deploy_ready.

## 34. Deploiement autorise v2.2.21 build 106 - message strict et boutons About

- Version publiee : 2.2.21 / build 106, noticeId `2026-11-28-v2.2.21-b106`.
- Correctif decrit : message de mise a jour strict pour les applications deja installees, avec installation native directe via `AndroidBridge.call('downloadUpdate'...)`, `downloadStatus` et `installUpdate`.
- About Android : `#about-android-install` declenche l'installation native, `#about-android-github` ouvre la page GitHub des versions. About iOS : `#about-ios-github` ouvre la meme page GitHub.
- Regle 147 : navigateur Edge personnel prioritaire pour toute tache web ou connexion a un compte ; aucunes identifiants capturees ou stockees.
- Encodage UTF-8 propre, `node --check` sur tous les JS, `py_compile`, `npm run check` et `npm run verify` au vert : RESULTAT SAIN, 71 pytest, 146 regles MD uniques, version locale/Render 2.2.21/106, notice identique, deploy_ready propre, sauvegarde OK, identite et controles de qualite OK.
- APK : `ClashIntelligence-v2.2.21-b106.apk`, 38 788 681 octets, SHA-256 `b9ebb2179e344976bf4586c7290886c346359a48afef678ac7f65a9f0468ea19`, copie dans `downloads/app.apk` et `deploy_ready/downloads/app.apk`, hashes identiques.
- GitHub : release `v2.2.21-b106` id `461356279` avec asset APK verifie ; catalogue du profil mis a jour et verifie.
- Render : `/api/version` 2.2.21/106, `/api/live/status` synced true, hash APK public identique au local.
- Aucun git push hors `deploy_ready`, aucun build iOS (Windows sans macOS/Xcode/signature Apple), aucun secret ni URL distante/token affiche ou modifie.


## 35. Diagnostic de mise a jour native - 28 novembre 2026

- Probleme : une mise a jour en ligne (Render/GitHub) n'apparaissait pas dans l'APK deja installe.
- Cause : `mobile/android/app/src/main/java/com/youssef/clashintel/MainActivity.java` demarrait WebView sur `file:///android_asset/index.html` au lieu du site en ligne ; l'APK utilisait donc ses assets embarques figes (ancienne interface et ancien `version.json`).
- Correctif local : demarrage remote-first via `web.loadUrl(REMOTE_URL)`, repli hors ligne conserve par `onReceivedError` vers les assets locaux, serveur public par defaut dans `getConfig()`, et `serverBase()` JS ignore les adresses locales en mode `file://`.
- Verifications : `node --check` app.js OK, `py_compile` backend/scripts OK, `npm run check` et `npm run verify` RESULTAT SAIN, 71 pytest verts, 146 regles MD uniques, version locale/Render 2.2.21/106 et notice identiques.
- Aucun deploiement : correctif local uniquement ; un nouvel APK doit etre compile/signe puis approuve pour que le telephone recoit le demarrage remote-first.

## 36. Deploiement du correctif APK remote-first - 28 novembre 2026

- Version : The Golden Beast 2.2.22 / build 107, noticeId `2026-11-28-v2.2.22-b107`.
- Cause corrigee : l'APK installé demarrait sur `file:///android_asset/index.html`; les deploiements Render/GitHub ne modifiaient pas le bundle deja installe.
- Correctif : demarrage WebView distant via `REMOTE_URL`, repli hors ligne conserve via `onReceivedError`, serveur public par defaut dans `getConfig()`, `serverBase()` JS ignore les adresses locales en `file://`.
- APK : `ClashIntelligence-v2.2.22-b107.apk`, 38 788 645 octets, SHA-256 `3633e8950a5be82a3ed68cdce061322691bd24773cd144cc9d5490108ee1c3b7`, copie dans `downloads/app.apk` et `deploy_ready/downloads/app.apk`.
- Deploy : `deploy_ready` commit `Deploy v2.2.22 b107 - correctif demarrage APK distant` pousse sur `origin/main`, statut propre; depot racine non touche.
- Public : `/api/version` 2.2.22/107, `/api/live/status` synced:true, `/download/app.apk` hash identique au fichier local.
- GitHub : release `v2.2.22-b107` id `461402089` avec asset APK; catalogue du profil README mis a jour (14 260 caracteres, tag present).
- Verifications : `node --check`, `py_compile`, `npm run check` et `npm run verify` RESULTAT SAIN, 71 pytest verts, 146 regles MD uniques, identite et invariants OK.
- Regle 147 respectee : navigateur Edge personnel prioritaire pour toute tache web; aucun navigateur agent utilise pour ce deploiement.
- Aucun secret, URL distante ni token affiche ou modifie. Aucun build iOS (Windows sans macOS/Xcode/signature Apple).


## 37. Distribution GitHub Releases et UX de mise a jour The Golden Beast - 28 novembre 2026

- Regle 148 ajoutee a `DOCUMENTATION_TOTALE.md` : GitHub Releases est le seul serveur de distribution ; stable uniquement ; comparaison de version ; verif taille et SHA-256 ; telechargement natif avec barre ; endpoint public `/download/app.apk` conserve.
- Ecran A propos : cartes `MISES A JOUR AUTOMATIQUES` (etat en temps reel) et `RECHERCHER MANUELLEMENT` avec bouton `VERIFIER LES MISES A JOUR`.
- `app.js` : `versionKey`, `isNewerVersion`, `setAboutUpdateStatus`, `refreshAboutUpdateStatus`, hook dans `checkVersion()`, gestionnaire du bouton manuel.
- `app.css` : styles scopes des nouvelles cartes, sans decalage ni defilement horizontal.
- Binaire renomme `TheGoldenBeast-v2.2.22-b107.apk` ; `scripts/build_apk.ps1` et `data/last_apk_build.json` adoptent la convention `TheGoldenBeast-vX.Y.Z-bN.apk`.
- Checks locaux : `npm run check` et `npm run verify` exit 0, RESULTAT SAIN, 71 pytest, 147 regles MD uniques, identite et qualite OK.

## 38. Correction critique de la mise a jour native - 28 novembre 2026

- Rapport utilisateur : erreur d'installation, barre a 100 % sans mise a jour, lien GitHub inactif.
- Causes corrigees : DownloadManager renommait le fichier en `-1.apk` alors que le pont natif memorisait le nom demande ; `window.open` dans la WebView ne ouvrait rien et bloquait le repli ; le panneau de mise a jour n'etait pas toujours affiche a l'ouverture.
- `MainActivity.java` : `downloadUpdate()` refuse toute URL non https, nettoie le nom de fichier, supprime un fichier existant du meme nom avant le telechargement et enregistre le chemin reel; `downloadStatus()` lit `COLUMN_LOCAL_URI` et conserve le chemin effectif; `installUpdate()` utilise ce chemin puis le nom puis une requete DownloadManager, avec FileProvider et ACTION_INSTALL_PACKAGE. La confirmation systeme Android reste obligatoire.
- `app.js` : `openExternalUrl()` passe par le pont natif en priorite et evite `window.open` dans la WebView; `showUpdateCta()` affiche immediatement le panneau; `startNativeUpdate() offre un repli GitHub en cas d'echec d'installation.
- Version portee a 2.2.23 / build 108 avec noticeId `2026-11-28-v2.2.23-b108`, cache service worker `blackbeast-v2.2.23`, APK `TheGoldenBeast-v2.2.23-b108.apk` (38 790 398 octets, SHA-256 `b0b9598c591c2296602de9b451b28921c830a8d217e96c451734cc77afd6a3b5`) et endpoint public `/download/app.apk` inchange.
- Regle 149 ajoutee : suggestions cochables a choix multiple a chaque tache et analyse continue du site.
- Controles : `npm run check` et `npm run verify` exit 0, RESULTAT SAIN, 71 pytest, 148 regles MD uniques; Render `/api/version` et `/api/live/status` synchronises.

## 39. Refonte UI mise a jour unique et suggestions cochables - 28 novembre 2026

- Suppression des deux boutons rouges dupliques (#btn-update-left, #btn-update-cta) dans index.html.
- Ajout d'un fond dedie #update-backdrop (z-index 95) derriere le panneau unique #update-panel (z-index 96).
- Alignement des icones et boutons Android via CSS scope (inline-flex, centrage, gap).
- Cartes suggestions cochables dans About : cases reelles, persistance localStorage cr_suggestions, compteur et bouton d'enregistrement.
- Regle 149 et regle capitale AGENTS.md renforcees : suggestions professionnelles multiples et cochables en fin de chaque projet.
- Version 2.2.24 build 109, noticeId 2026-11-28-v2.2.24-b109, APK TheGoldenBeast-v2.2.24-b109.apk (5f80b83178787a438fa9e6cb7102500345cee15656dab6ca6501e4c9aa3bf845).
- Checks locaux : generate/build/lint/pytest OK, 71 pytest, 148 regles MD uniques, identite/qualite OK.


## 40. Regles maitres 1 a 255 et refonte UI unique - 28 novembre 2026

- Regles maitres 1 a 255 integrees dans DOCUMENTATION_TOTALE.md et AGENTS.md, session unique, source de verite unique, controle Edge rule 251.
- Version 2.2.25 build 110, noticeId 2026-11-28-v2.2.25-b110, APK TheGoldenBeast-v2.2.25-b110.apk SHA-256 5a2c3a583dafe504d1c21641bb3eb303be973a18653329c19cafedf556c383b4.
- UI mise a jour unique : bouton gauche orthogonal, suppression de la cloche et du bouton rouge droite, panneau minimal avec telechargement direct et lien GitHub.
- Suggestions professionnelles cochables appliquees et forcees dans l application (localStorage cr_suggestions).
- Correctifs stabilite : analyse battlelog limitee a 30 entrees, gestionnaires DOM proteges, aucun gel au chargement.
- Checks locaux : npm run check et npm run verify exit 0, RESULTAT SAIN, 71 pytest, 255 regles MD uniques.


## 41. Mise a jour majeure 2.3.0 b111 - source de version unique

- Version 2.3.0 build 111, notice 2026-11-28-v2.3.0-b111.
- Source de version unique : manifeste distant /api/version, badges mis a jour au boot.
- Bouton À propos « Vérifier les mises à jour » : téléchargement direct avec barre ou lien GitHub.
- Ancien flux de mise a jour retire ; indicateur gauche unique conserve.
- npm run check SAIN sans serveur manuel (boot_check auto-serveur + repli statique Render).

## 42. Reconstruction native Flutter et APK veritable - 2026-11-28 17:44:12

- Architecture propre creee : `flutter_app/` (Flutter 3.50.1 / Dart 3.14.0, Android v2 embedding), `backend_python/` (API Flask locale), `js_web/` (modules JS propres), `github_repo/` (README et .gitignore).
- Aucune reference a Render dans les nouvelles sources ; backend local par defaut `http://127.0.0.1:5001`.
- Depot GitHub dedie cree et verifie dans Microsoft Edge : `The-Golden-Beast-API` (Public, description avec lien retour profil/site). Aucun autre depot touche, aucun push effectue.
- `flutter analyze` : No issues found (exit 0).
- `flutter build apk --release` : succes, APK `TheGoldenBeast-Flutter-v2.3.0-b111.apk`, 45540685 octets, SHA-256 `400f63fc9b284bf932c3239d7b4fdb7b040b57e48eeadc77851b153c8f144a3e`.
- Correctifs appliques : embedding v2 (`flutterEmbedding=2`), update_service dart (`response.stream`, `Uri.file`), http.dart nettoye, assets/.gitkeep, analysis_options.yaml, widget_test.dart, regeneration Android v2.
- Verifications locales : py_compile OK, node --check 4/4, pytest 71/71, npm run check RESULTAT SAIN (255 regles MD), robocopy /MIR sauvegarde mise a jour.

## 43. Version correctrice No-Render The Golden Beast - 29 novembre 2026
- Abandon definitif de Render : plus aucun appel onrender.com dans app.js, version.json, MainActivity.java, online_app.py, boot_check.py ni les pages d installation (29/11/2026).
- Distribution exclusivement via GitHub Releases API (manifest + asset APK) avec repli RAW.
- Version 2.3.1 / build 112, notice 2026-11-29-v2.3.1-b112, APK TheGoldenBeast-v2.3.1-b112.apk.
- SHA-256 : 941b1a86e092f0a9436fbb5ad14c6ed923fa0b8faadadb9899eee599e9995ade.
- Release v2.3.1-b112 publiee ; asset APK non attache via CDP ( limite du navigateur ), a ajouter manuellement dans Edge.
- npm run check : RESULTAT SAIN, 256 regles MD, 71 pytest.

## 29 novembre 2026 - Centralisation du dossier unique et suggestions retenues

Nouvelle organisation : tout le travail passe par `C:\Users\youssef\Desktop\dossier complet github`.
Cinq blocs restructurÃ©s : `00_PILOTAGE` (sources de verite), `01_THE_GOLDEN_CLEAN`
(v5.9.0 PC / 3.18.0+23 Android), `02_THE_GOLDEN_BEAST/source` (2.3.1/b112),
`03_SITE_GITHUB` (ex-GITHUB CONFIG), `OUTILS/flutter_sdk` ; elements obsolescent
isoles dans `_ARCHIVE` (snapshot 2.2.24/b109, Capacitor v1.0, brouillon 166 Mo).
Aucune suppression effectuee. Chemins absolus propages dans 34 fichiers textes.
PAT GitHub retire du remote de `deploy_ready` (rotation a faire cote GitHub).
`npm run generate` puis `npm run check` : code de sortie 0, 71 pytest, regles 257 uniques.
Suggestions professionnelles retenues (selection multiple, 8/8) : securite PAT/secrets,
organisation GitHub, SEO du site, accessibilite, performance/artefacts, coherence
identitaire, amelioration native, analyse reguliere. Details dans `SUGGESTIONS_PROFESSIONNELLES.md`.
Prochaine etape : validation de la liste de purge des artefacts regenerables.
## CORRECTIF 29 novembre 2026 - suppression totale de Render

Les URLs `the-black-beast.onrender.com` mentionnees ci-dessus sont historiques et
ne doivent plus etre utilisees. The Golden Beast 2.3.2 (build 113) est une
application native autonome : l'interface est embarquee dans l'APK, la mise a
jour est verifiee sur les GitHub Releases avec verification SHA-256, et le
site de reference est https://yousseftuto14.github.io/the-golden-beast.html .
Aucun serveur externe n'est requis au demarrage ni pour les mises a jour.
## 29 novembre 2026 - The Golden Beast 2.3.2/b113 : APK natif, SHA-256, fin de Render

Diagnostic : maintenance.json a true, Render en HTTP 503, release v2.3.1-b112 sans asset APK (repli 404).
Corrections : maintenance false, Render supprime totalement (code, pages, docs, boot_check local),
fetchVersionManifest exige un asset .apk, downloadUpdate/installUpdate verifient taille et SHA-256.
Version 2.3.2 / build 113, tag v2.3.2-b113, APK 38 791 760 octets, SHA-256
54639369b3846c06f2e6f04eb3ca83c8688f8c6e4ae741e994ae48bf9cbfa328, signe avec blackbeast-release.jks.
Build Gradle 8.9 / JDK 17 / SDK 35 reussi en 27s. npm run generate OK, npm run check code 0
(71 pytest, 54 fichiers lint, 257 regles, RESULTAT: SAIN). Commit local deploy_ready f54f5ba, sans push.
Site : VERSIONS_CENTRALES.json est la source unique lue par build-site-v2.mjs et build-readme.mjs ;
pages -v2, README profil, beast-readme.md et pages v1 corrigees, apercu verifie.
Publication GitHub Releases et pages site pretes : en attente du jeton GitHub (jamais stocke) ou d'une
session Edge authentifiee port 9223. Les versions v2.2.22-b107 et v2.2.23-b108 sont conservees.
Suggestions professionnelles 8/8 reconduites et detaillees dans SUGGESTIONS_PROFESSIONNELLES.md.
## 29 novembre 2026 - Publication reelle The Golden Beast 2.3.2-b113 et site synchronise

Release GitHub v2.3.2-b113 publiee via session Edge authentifiee (CDP 9223) : asset
TheGoldenBeast-v2.3.2-b113.apk, 38 791 760 octets, sha256 54639369b3846c06f2e6f04eb3ca83c8688f8c6e4ae741e994ae48bf9cbfa328
(verifie par API GitHub : digest distant identique). Versions b107 et b108 conservees.
README du depot the-black-beast cree ; README du profil YoussefTuto14 et 11 pages de
yousseftuto14.github.io commitees depuis VERSIONS_CENTRALES.json (pages invariantes verifiees SAME).
Rendu live verifie : 5.9.0 / 3.18.0 / 2.3.2-b113, lien APK direct, pas de Render ni de maintenance.
Audit Lighthouse sur la page d accueil : accessibilite 1, bonnes pratiques 1, SEO 1, aucun echec.
Purge journalisee effectuee : 5 061 fichiers, 1 549 483 624 octets, JOURNAL_PURGE.csv.
Signature GPG non publiee : aucune cle privee fournie (pas de .asc invente). Rotation du PAT a faire par Youssef.
## 29 novembre 2026 - Mise a jour directe dans la section A propos (The Golden Beast 2.3.3-b114)

Demande : le bouton Verifier les mises a jour doit comparer en temps reel la version installee
(fournie par AndroidBridge) a la derniere release GitHub, afficher clairement "A jour" ou
"Nouvelle version disponible", et proposer en bas de section deux options distinctes :
Option 1 installation en direct avec progression 0-100 % puis installation native avec gestion
des sources inconnues ; Option 2 telechargement sur GitHub.

Cause de la redirection vers le site : startNativeUpdate() avait un repli systematique
openExternalUrl(githubReleasesUrl()) sur TOUS les chemins d'erreur (fetch, asset absent,
downloadStatus -1, timeout, installUpdate). checkVersion() ecrasait en plus state.config.version
avec la version distante, ce qui rendait les libelles "a jour / nouvelle version" faux.
La permission ACTION_MANAGE_UNKNOWN_APP_SOURCES n'etait pas demandee cote Java.

Corrections : state.installedVersion/installedBuild separes de la version distante,
fetchVersionManifest() renvoie tag/releaseUrl, checkVersion() compare a la version installee,
refreshAboutUpdateStatus() affiche le statut et montre le bloc de deux options,
startDirectUpdate() ne redirige plus jamais vers le site sur erreur, getConfig() renvoie build,
ensureUnknownSources() + canRequestPackageInstalls() dans MainActivity.java, verification
taille + SHA-256 conservee. Version 2.3.3 / build 114 partout.

APK signe : TheGoldenBeast-v2.3.3-b114.apk, 38 793 030 octets, sha256
123fc9cc8c72a06d876cc8285e36a139c0147feaf7fe13b44dd0f8594ec050f0. Release v2.3.3-b114
publiee via Edge CDP 9223 avec asset verifie (digest distant conforme) ; b107, b108 et b113
conserves. 15+1 fichiers sources pousses via cdp6.mjs replacefile2 (version.json, index.html,
app.css, app.js, data.js, MainActivity.java, build.gradle, README.md du depot...), verification
distale : version.json 2.3.3/114, maintenanceMessage vide, aucun onrender.com.
README du profil YoussefTuto14 et pages github.io synchronises depuis VERSIONS_CENTRALES.json
(21 pages comparees au distant, 11 deja identiques). npm run generate OK puis npm run check
code 0 : 71 pytest, lint 54 fichiers, 257 regles MD, RESULTAT SAIN.
Signature GPG toujours en attente d'une cle privee ; rotation du PAT a faire par Youssef.
## 29 novembre 2026 - Suggestions professionnelles retenues (mise a jour directe A propos)

SÃ©lection multiple de Youssef apres la livraison de The Golden Beast 2.3.3-b114 :
- [x] Test Android rÃ©el (Ã  faire par Youssef : installer l'APK v2.3.3-b114, vÃ©rifier l'absence de bandeau de maintenance, tester les deux options de mise Ã  jour depuis Ã€ propos).
- [x] Signature GPG de l'APK Beast (en attente d'une clÃ© privÃ©e fournie par Youssef ; aucune signature inventÃ©e).
- [x] ContrÃ´le rÃ©gulier automatique (dÃ©jÃ  actif : automation every 7 jours, npm run check, prochaine exÃ©cution 06/12/2026).
- [x] Audit SEO/accessibilitÃ© (dÃ©jÃ  terminÃ© : Lighthouse site live accessibilitÃ© 1 / bonnes pratiques 1 / SEO 1, aucun Ã©chec).
- [ ] Rotation du PAT (non retenue dans cette sÃ©lection ; Ã  faire par Youssef sur GitHub si souhaitÃ©).

Ces Ã©tats sont consignÃ©s sans rÃ©Ã©criture de l'historique (append-only).

## 29 novembre 2026 - Deploiement complet The Golden Beast 2.3.4-b115 (option 2 via github.io)

Demande de Youssef : deploiement immediate, deux choix clairs pour la mise a jour depuis le telephone, chaine fiable apres chaque deploiement.

- Version 2.3.4 / build 115, tag v2.3.4-b115. APK local signe : TheGoldenBeast-v2.3.4-b115.apk, 38 793 161 octets, sha256 6ac06fe9581020b67edc008435ab921d078ef4041e5d9ef391116d2c1885eeae.
- Option 1 Installation en direct : telechargement APK dans l'application avec progression 0-100 %, verification taille + SHA-256 native, permission sources inconnues demandee puis installUpdate(). Aucun repli automatique vers le site sur erreur.
- Option 2 Via mon site github.io : siteDownloadsUrl() ouvre https://yousseftuto14.github.io/golden-beast-downloads.html ; cette page contient le lien APK direct et le lien GitHub.
- checkVersion() compare la version installee (natif) a la derniere release GitHub : affiche "A jour" ou "Nouvelle version disponible : vX-bN".
- Release GitHub v2.3.4-b115 publiee avec asset APK (digest distant conforme). Les versions b107, b108 et b114 restent conservees.
- Source GitHub poussee et verifiee identique au local ; site github.io publie (9 pages modifiees) et verifie identique au local ; README du profil et README du depot Beast a jour.
- npm run generate puis npm run check : code 0 (71 pytest, lint 54 fichiers, 257 regles MD, RESULTAT SAIN).
- verifier-chaine.ps1 : VERIFIER_CHAINE_OK (controles distants en WARN uniquement a cause du quota de l'API GitHub publique, deja verifies separement).
- Consignation append-only. Aucune suppression de fichiers.

## 29 novembre 2026 - Derniere partie : onglets uniques, suggestions et chaine fiable

Demande de Youssef : un seul onglet de navigateur par defaut, suggestions avec cases a cocher [ ], application de la derniere liste de suggestions et arret ensuite.

- Un seul onglet Edge/CDP utilise pour les operations GitHub : cdp6.mjs navigue dans l'onglet existant (replacefile2/createfile2). Un second onglet n'est ouvert que si une verification doit rester visible pendant une edition, avec explication prealable.
- Test automatique anti-regression ajoute dans tests/test_online.py : test_native_direct_update_never_falls_back_to_site verifie qu'aucun repli site n'existe dans startDirectUpdate() cote natif, que les quatre boutons GitHub passent par siteDownloadsUrl() et que les permissions sources inconnues sont demandees cote Java.
- Controle hebdomadaire etendu : controle_hebdo.ps1 enchaine npm run check, verifier-chaine.ps1, les pages live github.io (downloads, cv, the-golden-beast), la page release live et un HEAD sur l'asset APK. Rapport append-only dans RAPPORT_CONTROLE_HEBDO.md. Nouvelle automation active aut_2280584e0001DesD8RaeAu80Gs, every 7 days, prochaine execution 06/12/2026.
- Guide de publication CDP cree : 00_PILOTAGE/GUIDE_PUBLICATION_CDP.md (onglet unique, manifeste, build, site, release asset, push source et pages, verifications, depannage).
- Verification finale des 3 applications consignee dans 00_PILOTAGE/VERIFICATION_FINALE_3_APPS.md : Beast 2.3.4/b115, Golden Clean Android 3.18.0, Nettoyeur PC 5.9.0, sources distales conformes et aucune dependance serveur.
- Controle reel : CONTROLE_HEBDO_OK, verifier-chaine OK, 72 pytest, npm run check code 0.

Cette section est ajoutee sans reecriture de l'historique (append-only).

## 29 novembre 2026 - Correction pont natif et deploiement 2.3.5-b116

Demande de Youssef : erreur "Value undefined of type java.lang.String cannot be converted to JSONObject" lors de l'installation directe, decalage de version affichee (v2.3.3 en haut, 2.3.4 a l'accueil), et chaine de mise a jour fiable pour les membres.

Cause identifiee : native() dans mobile/www/js/app.js passait des objets JavaScript a AndroidBridge.call(String, String). Le WebView les convertissait en "undefined" ; new JSONObject("undefined") cote MainActivity.java levait une exception, renvoyait {"error": ...} et startDirectUpdate() abandonnait. Le badge haut affichait la version native installee tandis que l'accueil affichait la release distante ; checkVersion() passait "changed" au lieu de "newer" a showUpdateNotice(), d'ou le message incoherent "aucune mise a jour possible".

Corrections appliquees :
- native() serialise systematiquement le payload avec JSON.stringify ; MainActivity.java rejette defensivement null, vide, "undefined" et "[object Object]".
- renderInstalledVersion() unique : version installee (natif) et derniere release (GitHub) sont distinctes et affichees ensemble ; repli manifeste via raw.githubusercontent.com si l'API GitHub renvoie 403.
- Option 1 : installation directe dans l'application avec progression 0-100 % et verification taille + SHA-256 ; option 2 : passage par yousseftuto14.github.io puis GitHub, sans repli site sur les chemins d'erreur de l'option 1.
- Version 2.3.5 / build 116 centralisee dans VERSIONS_CENTRALES.json, version.json, app.js, data.js, build.gradle et notice_id.json.
- APK signe : TheGoldenBeast-v2.3.5-b116.apk, 38 793 792 octets, SHA-256 e2e9003d03211274cf979b939e87a8d52a3ad547def5cdced806f705f3c505fa.
- Release GitHub v2.3.5-b116 publiee avec asset verifie ; b107, b108, b114 et b115 conserves.
- Site github.io : pages guide-publication.html (guide + checklist avant publication) et rapport-deploiement.html (rapport dans "A propos") generees et liees ; controle automatique passe de hebdomadaire a quotidien (aut_2281387c00011kwfTrOpG5ajzE).
- npm run generate puis npm run check : code 0 (72 pytest, RESULTAT SAIN).

En attente externe : rotation du PAT par Youssef, fourniture d'une cle privee GPG pour le .asc (aucune signature inventee), test Android reel par Youssef. Aucun PAT affiche ni stocke. Historique append-only respecte.

## 29 novembre 2026 - Audit global et deploiement 2.3.6-b117

Demande de Youssef : analyse complete et approfondie du site, du profil GitHub, de The Golden Beast et des autres applications, puis application des suggestions validees, sans modification avant validation.

Constat principal : ReferenceError dans mobile/www/js/app.js (esc(installed) sans variable declaree) avalee par checkVersion(), ce qui empechait refreshAboutUpdateStatus() et le bouton "Verifier les mises a jour". L'application live github.io/beast/ etait encore en 2.3.1/b112 avec message de maintenance. Le flux RSS etait en 5.9.0/3.14.0, le changelog et les telechargements omtaient b113/b114/b115, la description du depot changelog annoncait encore 2.2.23, le topic flask etait present sur the-black-beast et le depot The-Golden-Beast-API etait vide.

Corrections appliquees :
- app.js corrige : esc(state.installedVersion || state.config.version || '') ; state 2.3.6/117 ; aucun repli site sur l'option 1.
- Versions centralisees dans VERSIONS_CENTRALES.json avec historique_installables [b116,b115,b114,b113,b108,b107] et versions_sans_apk.
- APK signe : TheGoldenBeast-v2.3.6-b117.apk, 38 793 924 octets, SHA-256 f797d8ca1e2583b5bc86d53a9cf45e06fe21f4672c29dc6329be818055d56f08.
- Release GitHub v2.3.6-b117 publiee avec asset verifie (digest conforme), b107/b108/b113/b114/b115/b116 conserves.
- Site github.io : feed.xml, sitemap.xml, changelog.html, golden-beast-downloads.html, the-golden-beast.html, cv.html, roadmap.html, guides.html, comparateur.html, guide-statut.html, README profil, guide-publication.html et rapport-deploiement.html synchronises ; github.io/beast/index.html remplace par une redirection et beast/version.json mis a 2.3.6/b117 sans maintenance.
- Pages v1 locales archivees dans 00_PILOTAGE/_ARCHIVE_V1/ et remplacees par des stubs non publicables.
- Depots GitHub : description du depot changelog mise a jour, topic flask retire de the-black-beast, README du depot historique The-Golden-Beast-API ajoute et description corrigee.
- npm run generate puis npm run check : code 0 (72 pytest, RESULTAT SAIN). verifier-chaine.ps1 : VERIFIER_CHAINE_OK.

En attente externe : rotation du PAT par Youssef, fourniture d'une cle privee GPG pour le .asc (aucune signature inventee), test Android reel par Youssef. Aucun PAT affiche ni stocke. Historique append-only respecte.
