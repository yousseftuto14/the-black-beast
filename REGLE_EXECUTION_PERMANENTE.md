# Règle d'exécution permanente — The Golden Beast

Cette règle s'applique à **chaque demande de Youssef**, y compris les signalements de problème et les ajustements rapides. Elle est conservée ici et dans `data/` (mémoire persistante du projet), et rappelée dans `DOCUMENTATION_TOTALE.md` (règle 79) et `MEMOIRE_CONVERSATIONS.md`.

## 1. Mémoire persistante

- Lire et appliquer `DOCUMENTATION_TOTALE.md` et `MEMOIRE_CONVERSATIONS.md` avant toute intervention.
- `MEMOIRE_CONVERSATIONS.md` est **append-only** : ajouter une entrée datée, jamais réécrire ni effacer l'historique.
- Mettre à jour `DOCUMENTATION_TOTALE.md` et ajouter l'entrée dans `MEMOIRE_CONVERSATIONS.md` à chaque intervention.
- Notes membres : simples, professionnelles, centrées sur l'utilisateur. Jamais d'IA/assistant, terminal, serveur local, fichiers/scripts internes, secrets ou tokens.

## 2. Modification, mise à jour, synchronisation

- Modifier directement dans la source `C:\Users\youssef\Desktop\dossier complet github\02_THE_GOLDEN_BEAST\source`, sans casser l'existant ni les éléments sensibles (`.env`, `Liban1998$`, clés API, identifiants techniques, URL, noms de dépôt).
- Incrémenter version/build/`noticeId` via `scripts/publish_release.py` quand requis.
- Synchroniser `deploy_ready` et les fichiers de suivi en direct, dont `mobile/www/travail_live.json`.
- Pousser/déployer selon les règles du projet ; vérifier local et Render avec `/api/version` et `/api/live/status`.

## 3. Page personnelle en temps réel + audit

- Ouvrir ou focaliser `mobile/www/travail.html` (page de suivi en direct) pour Youssef.
- Audit complet : erreurs console/JS/Python, cadrage, alignement, débordements, responsive, lisibilité.
- Réparer directement les anomalies constatées.
- Contrôles : `node --check`, `python -m pytest`, `python -m py_compile`.

## 4. Sauvegarde Bureau et réponse

- Une seule sauvegarde miroir, à la fin, une fois les fichiers stabilisés :
  `robocopy "C:\Users\youssef\Desktop\dossier complet github\02_THE_GOLDEN_BEAST\source" "C:\Users\youssef\Desktop\The Black Beast - SAUVEGARDE" /MIR`
- Vérifier par simulation avec `robocopy ... /L` que source et sauvegarde sont identiques.
- Réponse fluide et concrète : modifications/réparations, synchronisation local/Render, sauvegarde Bureau, page personnelle ouverte.

## Mise à jour native

Le bouton de mise à jour utilise le téléchargement et l'installation Android natifs, jamais le navigateur. Vérifier que `BuildConfig.VERSION_NAME` pilote la version affichée et que la grille du deck reste carrée après chaque ajout.

## Diagnostic par sélection

Demander à Youssef d'utiliser `?annotate=1` et de sélectionner la zone concernée ; lire `localStorage.cr_annotation` dans la page pour obtenir le sélecteur, la position et les dimensions avant toute correction.

## Travail structuré et transparent

Ne jamais se laisser déborder par plusieurs demandes successives : avancer calmement, une modification à la fois, dans l'ordre. À chaque réponse, distinguer clairement ce qui est **terminé et vérifié** de ce qui est **en cours**, et afficher l'état en temps réel dans `mobile/www/travail.html`. Mettre à jour la mémoire persistante à chaque tâche terminée et vérifier qu'aucune anomalie n'est introduite dans le site.

## Suggestions permanentes

À chaque réponse à Youssef, proposer au moins une suggestion d'amélioration concrète, même pour une petite demande. Ne jamais oublier.

## Icônes et mises à jour visibles

Exécuter `python scripts/icon_check.py` après chaque modification d'icônes ; `scripts/generate_icon_preload.py` régénère le préchargement des 186 images dans le service worker. Toute icône reste cadrée (contain, 1/1) avec son nom français. Le bouton « ● Mise à jour » signale les nouvelles versions chez les membres sans bloquer l'usage de l'application.

## Immobilisme de l'interface

Aucun élément déjà en place ne bouge lors de l'ouverture du mode développeur ou d'une mise à jour : panneau fixe, pas de transition de mise en page, place de la barre de défilement réservée. Seule la zone expressément demandée peut changer.

## Contrôle de démarrage

Exécuter `python scripts/boot_check.py` avant de déclarer un travail terminé et à chaque démarrage de session. Le rapport `data/boot_report.json` indique la santé du projet. Le script est non destructif : il ne modifie ni les secrets, ni les paquets, ni les fichiers de configuration.

## Rappel d'affichage et de stabilité

Aucune zone déjà fixe (grilles, boutons, en-têtes) ne doit bouger ou se redimensionner lors d'une modification. Toutes les icônes de cartes affichent leur nom français avec les suffixes Évolution/Héros. Le nom affiché dans l'APK et sur le site est uniquement « The Golden Beast », sans « Youssef ».

### Ancien rappel d'affichage

Le bandeau de maintenance affiche uniquement « The Golden Beast est en maintenance », sans « Youssef ». Aucun identifiant technique ne change (pseudo admin, sauvegarde, URL, clés `cr_*`, `Liban1998$`, `.env`).

## Antidote systématique (poison / médicament)

À chaque ajout de fonction, de données ou de contrôle (arène, tournoi, deck, message, compte), fournir **dans le même lot** le contrôle de suppression ou de réinitialisation correspondant, accessible dans le mode développeur, puis l'inscrire dans `DOCUMENTATION_TOTALE.md` et dans `MEMOIRE_CONVERSATIONS.md`. Exemple appliqué : les arènes ont désormais « 11 — ARÈNES (ANTIDOTE) » avec suppression d'une arène, retrait d'un joueur et effacement global. Aucun élément non ciblé ne bouge : le remède ne doit jamais devenir un nouveau poison.

## Auto-protection de l'administrateur

Aucune action de retrait (Kick, Ban, Mute) ne peut viser l'administrateur ou le développeur courant, ni côté interface ni côté API. La vérification est insensible à la casse et s'applique à toutes les routes administratives concernées. Le blocage doit toujours renvoyer un message clair. La présence en ligne est maintenue par un heartbeat régulier ; tout contrôle de présence ajouté doit pouvoir être actualisé et réinitialisé proprement, sans toucher aux sessions des autres membres.

## Références avant écriture et concentration

Avant chaque commande ou modification, consulter une source fiable (MDN, documentation Python, notes Supercell) pour valider la syntaxe et le vocabulaire. Ne pas toucher aux zones non concernées. Les commandes développeur sont regroupées dans « OUTILS SPÉCIAUX COMMANDE » ; toute action de blocage possède son antidote de déblocage, et le propriétaire n'est jamais bloqué par sa propre commande.

## Authenticite APK et synchro des suppressions

Toute action developpeur se propage au millimetre pres vers les APK externes installes via le lien public. Une suppression de message est journalisee puis annoncee a tous les clients ; le message retire ne doit jamais reapparaitre. Verifier la parite local / Render / APK (version, build, noticeId, hash du fichier servi) avant de clore. La production n utilise que des comptes officiels en ligne : aucun compte demo ou fictif par defaut, purge disponible si besoin. L avertissement de mise a jour comporte toujours un element cliquable Telecharger l application vers la page de telechargement en temps reel. Rappel permanent : temps reel fonctionnel, immobilisme, UTF-8 propre, verification web avant syntaxe, vocabulaire Clash Royale, anti-self-kick et antidote poison / medicament.

## Version APK superieure et nommage distinct

A chaque compilation, version, build et versionCode doivent etre strictement superieux au precedent (controle avant Gradle). Le binaire porte version et build dans son nom ; aucun fichier figure n est ecrase sans distinction. /download/app.apk est synchronise avec le dernier APK compile et verifie byte pour byte ; /mobile/install/ affiche la version en direct. Meme paquet et meme signature sont preserves. Un test simule une APK externe avec un ancien noticeId et verifie resynchronisation, suppression effective et lien de telechargement.

---

Règle permanente — ne jamais la contourner, même pour une petite demande.
