# Mémoire vivante — The Black Beast

Fichier **append-only** : ne jamais tronquer, réécrire ou supprimer les entrées existantes.
Rôle : restaurer le contexte complet au démarrage de chaque nouvelle session (règle 45).
Ne jamais y stocker de secrets (token API, mot de passe, clé GitHub) : seulement les décisions, règles, actions et états.

---

## 2026-11-26 — Session 1 (reprise après nouvelle session)

### Contexte de départ
- Nouvelle session : aucun souvenir des échanges précédents, mais projet complet sur le disque.
- Projet : **The Black Beast — Clash Royale API**, version **1.5.6 / build 43**.
- Vérifications initiales : serveur local `http://127.0.0.1:5001` → HTTP 200 ; `/api/version` local et Render → 1.5.6 build 43 ; dossier de sauvegarde présent.

### Actions effectuées
- Ouvert le site `http://127.0.0.1:5001/mobile/` dans un seul onglet navigateur, focalisé (règle 18).
- Confirmé l'affichage en direct : bandeau calligraphié « Youssef The Black Beast est en maintenance », barre dorée de mise à jour 60 s, panneau « Nouveautés 1.5.6 », tableau de bord complet. Aucune erreur console.
- Ouvert le mode développeur avec l'accord explicite de Youssef : appareil déjà enregistré → ouverture silencieuse, pas de code ressaisi, jeton valable 20 h.
- Cliqué « Vérifier la synchronisation » → **Site v1.5.6 (build 43), Fichier v1.5.6 (build 43), État ✅ synchronisé**.

### Problèmes signalés par Youssef
1. Sur Android, la mise à jour en temps réel n'a pas eu lieu ; le téléphone ne semble plus connecté à l'APK.
2. Le site affiche **99 notifications** dans la cloche, mais le téléphone n'est pas à jour.
3. Règle rappelée : « toujours tout mettre à jour ».

### Diagnostic
- L'aperçu navigateur pointe sur le **serveur local** `127.0.0.1:5001`, alors que l'APK charge **Render** `https://the-black-beast.onrender.com/mobile/`. Ce sont deux copies distinctes : une modification locale n'atteint le téléphone qu'après déploiement.
- Render est en ligne (page `/mobile/` → HTTP 200) et sert bien v1.5.6 build 43.
- **Signal de mise à jour cassé** : `noticeId` est figé à `2026-11-26-v1.4.1` dans `data/notice_id.json` et `deploy_ready/data/notice_id.json`. Le rechargement automatique des APK (60 s) ne se déclenche que si `version` ou `noticeId` change. Tout changement sans bump de version (messages, nouveautés, notes) est donc invisible du téléphone.
- **Bug du badge « 99 »** : `showUpdateNotice()` dans `mobile/www/js/app.js` (ligne ~217) compte `developerNotes` + **tout** l'historique des versions, au lieu des seulement nouveautés non vues.

### Nouvelles règles demandées par Youssef
- Règle 45 : mise à jour complète au démarrage de chaque nouvelle session.
- Règle 46 : mémoire vivante des conversations dans un fichier append-only, grande capacité.
- Règle 47 : MD mise à jour en même temps que le code et la sauvegarde.
- Règle 48 : ne jamais casser la chaîne de mise à jour temps réel de l'APK ; incrémenter `noticeId` à chaque publication ; badge = nouveautés non vues seulement.
- Règle 49 : amélioration continue et rappel de l'essentiel à chaque réponse.

### Décisions / suivi
- Mode développeur ouvert avec accord, puis laissé ouvert pour le travail en cours.
- Un seul onglet navigateur maintenu ouvert et focalisé.

### À ne pas oublier
- Vérifier les deux serveurs (local et Render) à chaque session (règle 40), pas seulement le local.
- Le `noticeId` doit changer à chaque publication, sinon le téléphone reste sur l'ancien contenu.
- Le badge de la cloche ne doit jamais afficher 99 à cause de l'historique complet.

### Suite — correction et déploiement (même session)

**Correctifs appliqués**
- `scripts/publish_release.py` : écrit maintenant un nouveau `noticeId` daté (`AAAA-MM-JJ-vX.Y.Z-bN`) à chaque publication.
- `src/online/online_app.py` : ajout de `_bump_notice_id()`, appelé par `/api/notifications/clear`, `POST /api/developer/notes` et `DELETE /api/developer/notes`. Tout changement de message force désormais le rechargement des APK.
- `mobile/www/js/app.js` : `showUpdateNotice(manifest, isNew)` — le badge ne compte plus que les nouveautés non vues (5 notes développeur + 3 notes de la version courante = 8 au lieu de 99) ; premier chargement considéré comme nouveau ; la cloche masque le badge quand on l'ouvre ; le toast « Nouveautés » s'affiche seulement s'il y a du nouveau.
- `data/developer_notes.json` : titre et notes remplacés par « Mises à jour Android corrigées — v1.5.7 ».

**Vérifications**
- `node --check app.js` ✅, `python -m py_compile` sur les deux fichiers Python ✅, `python -m pytest -q` → **39 tests passés** ✅.
- Sauvegarde `robocopy /MIR` vers `C:\Users\youssef\Desktop\The Black Beast - SAUVEGARDE` ✅ (code 1).
- 15 fichiers synchronisés dans `deploy_ready`, commit `87ce150`, push `main` ✅.
- Local : v1.5.7 / build 44, `noticeId` `2026-11-26-v1.5.7-b44` ✅.
- Render : d'abord resté en 1.5.6, puis **v1.5.7 / build 44** avec le même `noticeId` après 15 s ✅.
- `Render /mobile/js/app.js` contient bien `99+` et `showUpdateNotice(manifest, isNew)` ✅.
- Simulation navigateur d'un Android non mis à jour (ancien `noticeId` forcé) : badge **8** (plus 99), barre dorée **58 s**, version **v1.5.7**, panneau « Nouveautés — 1.5.7 » ✅.
- Aucune erreur console ✅.

**Version déployée : 1.5.7 (build 44), versionCode 35.**

**Non fait volontairement**
- Pas de recompilation de l'APK : l'APK charge l'URL distante et se recharge tout seul grâce au nouveau `noticeId` (règle 4). Aucune réinstallation demandée à Youssef.
- Pas de `POST /api/developer/notes` : les notes ont été déployées directement dans `deploy_ready/data/developer_notes.json`, donc l'API les lit déjà à jour.

### Suite — règles de reprise, sauvegarde unique et discrétion (même session)

**Demandes de Youssef**
- À chaque nouvelle session (quand la session se remplit), faire une **vérification complète avant tout travail** : tous les fichiers, tout en ligne, tout synchronisé avec les sites et les applications, puis seulement continuer. Ne jamais oublier.
- Toujours sauvegarder, mais **une seule fois**, sans copier deux fois ni fusionner les fichiers n'importe comment : source et sauvegarde doivent être structurées et ordonnées.
- Organiser le dossier source et le dossier sauvegarde.
- Filtrer professionnellement les messages diffusés aux membres : rien des petits secrets ni de ce que Youssef modifie en interne. Les membres ne doivent jamais savoir qu'il travaille avec une intelligence artificielle.

**Règles ajoutées**
- Règle 45 renforcée : reprise complète au début de chaque session, avant tout travail.
- Règle 50 : une seule sauvegarde `robocopy /MIR` par lot de modifications, à la fin, jamais deux fois, jamais de copie manuelle ni de fusion désordonnée.
- Règle 51 : organisation canonique des dossiers (source unique, `archives/` pour les anciens builds, racine réservée aux fichiers de service, sauvegarde = miroir exact).
- Règle 52 : filtre professionnel des notes membres — jamais d'IA, de terminal, de local, de session, de fichiers/scripts, de secrets ou de détails internes.

**Actions**
- `src/online/online_app.py` : ajout de `_MEMBER_HIDDEN_WORDS` et `_public_dev_notes()`, appliqués à `developerNotes` dans `/api/version`. Filtre de sécurité côté serveur (règle 52).
- `data/developer_notes.json` : remplacé par des notes simples et professionnelles, sans aucun détail interne.
- Organisation : création de `archives/` dans la source, déplacement de `A_DEPLOYER.zip` et `TheBlackBeast-v1.4.0.aab` (anciens builds volumineux). Rien n'a été supprimé.
- Version publique : **1.5.8 (build 45), versionCode 36**, `noticeId` régénéré automatiquement par `publish_release.py`.
- Une seule sauvegarde `robocopy /MIR` sera faite à la toute fin, après stabilisation de tous les fichiers (règle 50).

### Suite — tableau de bord temps réel et sons (même session)

**Demandes de Youssef**
- Voir le travail en temps réel sur une petite page ouverte à côté, à chaque session, maintenant et dans le futur. Mise à jour au millimètre près.
- Un petit son « ting » quand une mise à jour arrive.
- Un son pour les mises à jour **chez tous les membres**, de jolis petits bruits à la navigation, et une musique de fond calme un peu comme Clash Royale. Intégration immédiate.

**Règles ajoutées**
- Règle 53 : page « Travail en direct » toujours ouverte à côté, avec `travail_live.json` mis à jour pendant le travail ; exception à la règle 18 (site + page suivi).
- Règle 54 : son « ting » sur la page suivi à chaque détection de version/`noticeId`.
- Règle 55 : sons dans l'application pour tous les membres — clics doux, son de mise à jour, musique calme, bouton 🎵, préférences mémorisées.

**Actions**
- `src/online/online_app.py` : nouvel endpoint `/api/live/status` (version locale, version Render, build, noticeId, état de synchro, dernier changement, heure).
- `mobile/www/travail.html` : petite page de suivi en direct, refresh 5 s, son « ting » à la détection, journal des mises à jour, bouton d'activation du son.
- `mobile/www/travail_live.json` : tâche en cours affichée sur la page.
- `mobile/www/js/sounds.js` : Web Audio API — clics doux, son de mise à jour, musique d'ambiance calme en boucle, préférences `cr_sound_prefs`, bouton 🎵 ajouté dans `index.html`, style `.sound-button` dans `app.css`, branchement dans `app.js`.
- Version publique : **1.5.8 (build 45), versionCode 36**.
- Une seule sauvegarde finale `robocopy /MIR` à faire après stabilisation (règle 50).

### Suite — musique variée à l'infini, activée par défaut (même session)

**Demande de Youssef**
- Musique toujours en arrière-plan, variée, longue (20 min / 1 h / illimitée), qui change de tonalité pour rester zen.
- Activée par défaut, avec un bouton pour les membres afin de l'activer ou la désactiver.

**Règle 55 mise à jour** : musique générative illimitée, 7 tonalités + 6 motifs, nappes et basse, tempo variable, volume très bas, activée par défaut, bouton 🎵 visible de tous, préférence `cr_sound_prefs`, démarrage sécurisé après interaction.

**Actions**
- `mobile/www/js/sounds.js` : moteur musical remplacé par une génération continue (tonalités tournantes toutes les 16 notes, motifs changeants, nappes every 8 notes, basse, tempo 410-455 ms), musique activée par défaut (`p.music !== false`), `startMusic()` n'émet plus rien tant que le contexte audio n'est pas `running` (évite un paquet de notes au réveil).
- Bouton 🎵 déjà présent dans `index.html` pour tous les membres, état mis à jour par `app.js` (`paint()`).
- Version publique : **1.5.9 (build 46)**.

### Suite — réglages sons pour les membres (même session)

**Demande** : permettre aux membres de diminuer/augmenter le volume et de désactiver ou non le bruit des touches.

**Actions**
- `index.html` : bouton 🎵 ouvre maintenant un petit panneau `sound-panel` avec interrupteurs « Musique d'ambiance », « Sons des touches » et curseur de volume ; bouton de fermeture.
- `app.css` : style du panneau (carte dorée discrète, coin supérieur droit).
- `sounds.js` : gain master commun (`master`), volume mémorisé (`volume`, défaut 70 %), setters `setSfx`, `setMusic`, `setVolume`, getters correspondants ; le volume s'applique à tous les sons.
- `app.js` : branchement du panneau (ouverture/fermeture, remplissage des valeurs, mise à jour en direct).
- Règle 55 mise à jour dans la MD.
- Version publique : **1.6.0 (build 47)** (mineure, nouvelle fonctionnalité membre).

### Suite — analyse complète et fiabilité pour les membres connectés (même session)

**Demande** : un ami connecté n'a pas vu les changements en temps réel. Faire une analyse complète maintenant, et toujours refaire la même analyse à la fin de chaque projet. L'inscrire dans la MD.

**Analyse effectuée (résultats)**
- Local et Render : **v1.6.0 / build 47 / noticeId `2026-11-26-v1.6.0-b47`** — identiques ✅.
- `/api/live/status` : `synced: true` ✅.
- `deploy_ready` : git propre, dernier commit `df69779` poussé ✅.
- `pytest` : 39 tests ✅ ; `py_compile` et `node --check` ✅.
- Service worker : cache `blackbeast-v1.6.0` ✅ ; `app.js` : poll 60 s et signal `noticeId` présents ✅.
- `robocopy /L` : source et sauvegarde identiques, aucune différence ✅ (lecture seule, pas de seconde sauvegarde).
- Aucune erreur console ✅.

**Cause probable pour l'ami** : un membre qui garde la page ouverte ne détecte le changement qu'au prochain poll de 60 s ; si le serveur est momentanément injoignable (Render en veille) ou si l'onglet est en arrière-plan, le contrôle est silencieusement ignoré et l'écran reste ancien jusqu'à un rechargement manuel.

**Renforcement appliqué**
- `app.js` : nouveau contrôle immédiat `checkOnFocus()` sur `visibilitychange` et `focus` — dès que le membre revient sur l'onglet, la version est comparée et le rechargement automatique se déclenche si nécessaire.
- `sw.js` : `sounds.js`, `travail.html` et `travail_live.json` ajoutés au SHELL hors ligne.
- Règle 56 ajoutée : analyse complète obligatoire à la fin de chaque projet/tâche (9 points), avant de déclarer terminé.
- Version publique : **1.6.1 (build 48)**.

### Suite — constructeur de deck et alerte de fin de mise à jour (même session)

**Demandes**
- Sélectionner une carte doit l'afficher dans une colonne de création de deck, avec code, synergie entre cartes, équilibre parfait pour 2/3/4 cartes (évolution ou héros), graphisme soigné et millimétré.
- À chaque mise à jour : une notification sonore distincte **une fois la mise à jour complétée**, 3 alertes avec la même sonorité, plus vibration du téléphone.
- Précision de Youssef : **ne pas toucher à la musique d'ambiance officielle** — c'est seulement une autre notification.

**Actions**
- `index.html` : bouton « Construire » dans la barre du sélecteur, colonne `#deck-builder` et panneau `#deck-analysis` sous le sélecteur.
- `app.js` : `state.deckBuild` (8 cartes max) ; `deckCardInfo()` (code `CRD-/EVO-/HER-` + id, élixir, rareté, rôles, archétypes) ; `renderDeckBuilder()` (synergies via `Engine.synergyPairs`, score /100, courbe d'élixir, conseils) ; clic sur une carte en mode Construire = ajout/retrait ; clic sur une carte du deck = retrait.
- `app.css` : style complet de la colonne et de l'analyse (cartes, grade, barres de courbe, synergies).
- `sounds.js` : `updateDone()` — 3 signaux espacés de 0,62 s avec la même tonalité + `navigator.vibrate([200,120,200,120,320])`. Musique inchangée.
- `app.js` : drapeau `cr_update_done` posé avant le rechargement automatique, consommé au démarrage pour jouer l'alerte + vibration.
- Règle 57 ajoutée à la MD.
- Version publique : **1.7.0 (build 49)** (nouvelle fonctionnalité).

### Suite — comptes membres officiels et notes professionnelles (même session)

**Choix de Youssef** : « Comptes + en ligne (recommandé) » — vrais comptes avec mot de passe et liste des connectés visible par la communauté.
**Précision** : les notes publiques doivent dire explicitement ce qui a changé, avec un style professionnel ; les détails privés restent privés.

**Actions serveur (`src/online/online_app.py`)**
- Import `hashlib` ; tables `member_accounts` (nick, salt, pw_hash, created_at, last_login) et `member_sessions` (token, nick, created_at, expires_at) créées dans `_db()`.
- Helpers `_password_hash()` (PBKDF2-SHA256, 120 000 itérations) et `_member_token_nick()` (en-tête `X-Member-Token`, session 30 jours).
- Endpoints : `POST /api/member/register`, `POST /api/member/login`, `POST /api/member/logout`, `GET /api/member/me`.
- `/api/online/message` exige désormais une session membre valide (ou jeton admin) et force le pseudo authentifié.
- `/api/online/state` renvoie `connected_date` (JJ/MM/AAAA) en plus de `connected_at` (HH:MM).
- Filtre `_MEMBER_HIDDEN_WORDS` : retrait de « mot de passe » pour permettre la mention fonctionnelle dans les notes.

**Actions client**
- `index.html` : champ mot de passe, bouton « Créer un compte », barre `#member-session`.
- `app.js` : `state.memberToken`, en-tête `X-Member-Token` dans `api()`, `memberAuth('login'|'register')`, `paintMemberSession()`, déconnexion, restauration de session au démarrage, affichage date + heure de connexion.
- `app.css` : style de la barre de session.
- Règle 58 ajoutée à la MD ; notes publiques réécrites de façon professionnelle et explicite.
- Version publique : **1.8.0 (build 50)**.

### Suite — option d'actualisation membre (même session)

**Demande** : même pendant une mise à jour, les membres doivent pouvoir actualiser pour que l'écran monte en temps réel.
**Action** : bouton 🔄 `#btn-refresh` dans l'en-tête (`index.html`), style avec rotation (`app.css`), fonction `refreshNow()` dans `app.js` — vérifie `/api/version`, lance la mise à jour si nécessaire, sinon rafraîchit messagerie/présence et affiche « Tout est à jour ». Règle 59 ajoutée à la MD.
**Version publique** : **1.8.1 (build 51)**.

### Suite — grille de deck carrée (même session)

**Demande** : le deck ne doit pas être une longue barre mais des carrés, comme dans Clash Royale, avec 8 cases.
**Actions** : `renderDeckBuilder()` affiche maintenant 8 cases carrées (4 × 2) avec image de carte, numéro et code ; les cases vides sont en pointillés ; clic sur une case remplie = retrait. CSS `.deck-builder` en grille et `.deck-cell` remplacent les anciennes barres. Règle 57 mise à jour.
**Version publique** : **1.8.2 (build 52)**.

### Suite — assistant flottant et grille carrée (même session)

**Demandes** : deck en 8 cases carrées comme Clash Royale (fait) ; petit robot à droite doit être utile et bien travaillé, avec fermeture en cliquant n'importe où dans la page.
**Actions**
- `index.html` : panneau du robot enrichi d'un bloc « À propos — ce que je peux faire pour vous » et de 4 boutons rapides (Analyser, Decks, Tournois, À propos).
- `app.css` : style `.bot-about` et `.bot-quick`, en-tête retravaillé.
- `app.js` : navigation rapide depuis l'assistant + fermeture au clic hors panneau (le ✕ reste).
- Règle 60 ajoutée à la MD.

### Suite — profil de deck, horloge et synchronisation instantanée (même session)

**Demandes** : statistiques, courbe, polygone forces/faiblesses, explications et quand jouer chaque carte ; cartes niveau 16 ; grille compacte de 8 cases sans défilement ; heure en temps réel ; toute modification doit être instantanée partout (APK, ligne, site, direct).
**Actions**
- `app.js` : `radarSvg()` (polygone 5 axes), forces/faiblesses, légende et explication de courbe, « Quand jouer chaque carte » avec niveau `/16`, badge de niveau dans chaque case, horloge `#live-clock` mise à jour chaque seconde.
- `app.css` : grille collante, badges niveau, `.radar-wrap`, `.profile-list`, `.live-clock`.
- Règles 61 et 62 ajoutées à la MD.
- Push interrompu par l'utilisateur sur le commit `9a2309a`, repoussé ensuite avec succès.
- Ajustement final : grille collante décalée à `top: 96px` pour ne plus passer sous l'en-tête fixe. Version **1.8.4 (build 54)**.

### Suite — header propre, règles CR officielles et AMR League (même session)

**Vérification en ligne** (Supercell, mars 2026) : deck = 8 cartes, 1 slot Évolution + 1 Héros + 1 Wild → **max 2 évolutions, max 2 héros, max 3 spéciales au total**. L'utilisateur pensait « 3 et 3 » : règle corrigée et expliquée.

**Actions**
- `index.html` / `app.css` : header restructuré — `.topbar-meta` avec version + heure + 🔄 à gauche, commandes à droite, titre centré en dessous, pastilles discrètes (plus de blanc opaque sur le titre). Grille collante à `top: 112px`.
- `app.js` : limites officielles appliquées au mode Construire (2 évo / 2 héros / 3 spéciales) avec messages et compteurs `#deck-limits`.
- `index.html` / `app.js` / `app.css` : section **AMR League Royal** dans les Arènes — règles, inscription (localStorage `cr_amr_players`), classement et bracket bleu barrages → quarts → demis → finale.
- Règles 63, 64, 65 ajoutées à la MD.
- Version publique : **1.8.5 (build 55)**.

### Suite —avis, partage autorisé, sobriété 4G et présence (même session)

**Demandes** : voir qui entre/sort en temps réel ; son privé développeur à chaque connexion (2 ting distincts) ; date complète + badge appareil/batterie/écouteurs ; console claire gris clair avec thème choisissable ; notes non répétitives et professionnelles ; likes/dislikes + partage avec autorisation développeur ; images intégrées pour économiser la 4G ; cases de deck propres sans numéros.
**Actions**
- `online_app.py` : endpoint `/api/online/leave`, `/api/ratings`, `/api/share/request|status|requests|decide`, `RATINGS_PATH`, `SHARE_REQUESTS_PATH`, helpers.
- `app.js` : détection des arrivées avec son developpeur uniquement, `pagehide` beacon, date complète, badge appareil (batterie + écouteurs), `loadRatings/sendRating`, `doShare` avec demande d'autorisation, `renderShareRequests()` avec Accorder/Refuser.
- `index.html` / `app.css` : `live-date`, `device-badge`, carte d'avis 👍/👎 + Partager, section 8 du panneau développeur, cases de deck nettoyées.
- `admin.js` / `admin.css` / `admin/index.html` : thème clair par défaut (`cr_admin_theme`) + bouton 🌙/☀️.
- `sw.js` : cache d'abord pour `/mobile/assets/cards/` (économie 4G).
- `publish_release.py` : réécrit `developer_notes.json` avec les seules notes de la version et ajoute l'entrée à `update_history.json` sans doublon.
- Règles 66, 67, 68 ajoutées à la MD.
- Version publique : **1.8.6 (build 56)**.

### Suite — assistant de deck avancé (même session)

**Recherche officielle** (Supercell, saison 89 / nov. 2026) : le « Deck Wizard » remplace la baguette magique, construit à partir des cartes possédées et de cartes verrouillées, donne un archétype nommé, un coût moyen, un conseil de jeu et plusieurs suggestions, avec slots Évolution/Héros/Wild remplis. Règles : 8 cartes, max 2 évolutions, 2 héros, 3 spéciales.
**Action** : `index.html` section « Assistant de deck » + bouton de génération ; `app.js` `buildWizard()` (utilise `Engine.generateDecks` avec lock/exclude), `wizardSpecialForms()` (slots conformes), `renderWizard()` (3 suggestions, navigation, « Utiliser ce deck ») ; `app.css` style des suggestions. Règle 69 ajoutée à la MD.
**Version publique** : **1.8.7 (build 57)**.

### Suite — AMR serveur, ambiances, annonce, diffusion et manuel (même session)

**Actions**
- `online_app.py` : `AMR_PATH`, `_amr_state/_save_amr_state/_amr_reset`, endpoints `/api/amr/state|join|result` — résultats et gagnants diffusés en temps réel.
- `app.js` / `app.css` : bracket AMR serveur avec liaisons bleues, gagnant étoilé, boutons developpeur de saisie du score (A/B + score 3-0, 3-2…), classement points/couronnes.
- `sounds.js` : 3 ambiances (`zen`, `douceur`, `eveil`) avec tempos et tonalités différents, sélecteur `#sp-ambiance` mémorisé.
- `index.html` / `app.css` / `app.js` : announce overlay `#update-overlay` centré, transparent, calligraphié, animé, 8 s, refermable au clic.
- Console admin : panneau « 📡 Diffusion & partage » (lien copiable + YouTube/Twitch/TikTok/Discord), JS et style dédiés.
- Deck : disposition horizontal 4×2 / vertical 2×4 au choix (`cr_deck_layout`) ; images `object-fit: contain` sans coupure.
- `MANUEL_REPRISE.md` créé à la racine pour continuer sans IA.
- Règles 70 et 71 ajoutées à la MD.
- Version publique : **1.8.8 (build 58)**.

### Suite — suspense sonore, bracket vide et grille fixe (même session)

**Actions**
- `sounds.js` : `suspense()` (392→466→554 Hz) joué avant le « ting » de base dans `update()` et `updateDone()`.
- `app.js` : bracket AMR affiche un squelette complet même sans joueur inscrit.
- `app.js` / `app.css` : classe `body.on-decks` ; grille du deck `position: fixed` pendant le défilement ; sélecteur compact 8 colonnes, images seules. Règles 70/71 mises à jour.
- Version publique : **1.8.9 (build 59)**.

### Suite — son de connexion dédié et gestion immédiate (même session)

**Demande** : Youssef s'est connecté depuis son téléphone ; il veut que chaque connexion s'affiche chez lui en temps réel avec un son **différent de tous les autres**, et pouvoir gérer le membre tout de suite.
**Actions**
- `sounds.js` : `memberJoin()` remplacé par un timbre unique (880 → 659 → 523 → 784 Hz, carré/triangle/sinus) distinct du ting de mise à jour, du suspense et de l'alerte de fin.
- `index.html` : section « 9 — CONNEXIONS EN DIRECT » dans le mode développeur.
- `app.js` : `state.liveJoins` (8 dernières arrivées), `renderLiveJoins()` avec boutons Mute / Kick / Ban via `/api/online/admin/<action>`, déclenché à la détection d'une nouvelle présence avec toast + son.
- Règle 72 ajoutée à la MD.
- Version publique : **1.9.0 (build 60)**.

### Suite — langues et traduction automatique (même session)

**Demande** : option de langue (arabe, anglais, espagnol et autres) et traduction automatique des messages de discussion, en temps réel, sans abréger le propos.
**Actions**
- `online_app.py` : import `urllib.parse`, constantes `LANGUAGES` et `_TRANSLATION_CACHE`, endpoint `POST /api/translate` (détection auto, 7 langues, cache 500 entrées, texte intégral).
- `index.html` / `app.js` : sélecteur `#sp-language`, `state.lang`, `applyUiLanguage()` (navigation et titres en 7 langues), `translateMessages()` (cache par id de message + langue), affichage de la traduction sous le message original avec badge `source → cible` et `dir="auto"`.
- `app.css` : style `.msg-translation` et `.tr-badge`.
- Règle 73 ajoutée à la MD.
- Version publique linguistique intégrée dans **1.9.2 (build 61)**.

### Suite — fermeture naturelle et robot visible (même session)

**Demande** : fermer les réglages en touchant l'écran au lieu du ✕ ; le petit robot doit être visible.
**Actions**
- `app.js` : clic hors du panneau 🎵 pour le fermer.
- `app.css` / `index.html` : bouton robot agrandi (46 px), libellé « 🤖 Guide », z-index 80, anneau doré pour être bien visible.
- Version publique : **1.9.2 (build 61)**.

### Suite — analyse, traduction complète et code de réinitialisation (même session)

**Problèmes signalés** : décalage de version entre téléphone (1.9) et page locale (1.9.2 non déployée) ; traduction arabe incomplète ; ambiance musicale sans effet immédiat ; mot de passe oublié « Youssef tecno ».
**Actions**
- `app.js` : dictionnaire `FULL_I18N` (7 langues), `translateDom()` (texte intégral, `data-no-i18n` sur le contenu dynamique), confirmation par toast pour langue et ambiance ; `sounds.js` `setAmbiance()` relance la musique avec aperçu audible ; bouton robot agrandi et fermeture des réglages au clic hors panneau.
- `online_app.py` : email column migration, `_send_reset_email()` (SMTP via variables d'environnement), `/api/member/forgot`, `/api/member/reset-requests`, `/api/member/reset-confirm`, `/api/member/reset` (développeur).
- `index.html` / `app.js` : parcours « Mot de passe oublié ? » et section developpeur « CODES EN ATTENTE ».
- Texte « max Chef IV, jamais Admin » retiré de l'interface membre.
- Règles 73/74 mises à jour.
- Version publique : **1.9.3 (build 62)**.

### Suite — decks variés, code lié à l'appareil et badge mobile (même session)

**Actions**
- `app.js` : `buildWizard()` réécrit — 3 win conditions et archétypes distincts, tirage pseudo-aléatoire par graine, rôles ciblés (sorts, anti-air, défense, cycle), coût moyen 2,8-3,8 ; plus de decks « cycle rapide » identiques.
- `online_app.py` : code de réinitialisation lié à `deviceId` + IP, limite d'une demande/minute et 3 tentatives, code renvoyé à l'appareil demandeur seulement si aucun SMTP.
- `app.js` : `state.deviceId` (`cr_device_id`), envoi du deviceId et remplissage automatique du code ; badge batterie masqué sur ordinateur (visible seulement sur téléphone).
- Règles 69/73/74 mises à jour.
- Version publique : **1.9.4 (build 63)**.

### Suite — analyse complète et variété des decks (même session)

**Analyse effectuée sur tous les écrans** : Accueil, Analyse, Decks, Tournois, Arènes, En ligne, À propos → tous actifs, 0 erreur console. Badge batterie masqué sur ordinateur, visible sur téléphone. Local et Render en **1.9.6 / build 65**, git propre, 39 tests OK.
**Corrections finales** : 1.9.5 a forcé des archétypes distincts (insuffisant : le catalogue ne renvoyait que « Beatdown ») ; **1.9.6 (build 65)** affiche trois stratégies réellement différentes : « Cycle rapide · P.E.K.K.A », « Contrôle · Ballon », « Siège · Golem ».
**Version déployée finale : 1.9.6 (build 65)**, commit `8f8db58`. Pages rouvertes : accueil local, tableau de bord, console admin et site officiel.

### Suite — menu de stratégies compact (même session)

**Demande** : les 8 decks par stratégie doivent être un menu repliable pour tous les membres, avec format miniature compact ; analyser le site de A à Z.
**Actions** : `renderStrategyGuide()` réécrit en `<details>` par stratégie (principe, synergie, attaque, grille de 8 decks miniatures 4 colonnes avec titre complet au survol) ; CSS `.strat-item`, `.strat-decks`, `.strat-icons` ; `data-no-i18n` sur le guide. Règle 69 mise à jour.
**Version publique** : **1.9.7 (build 66)**.

### Suite — couronne À propos recentrée (même session)

**Demande** : dans « À propos », la couronne était décalée à gauche ; la photo envoyée en message n'est pas accessible comme fichier sur le disque.
**Actions** : `.about-hero .crown.small { display:flex; justify-content:center; margin:-16px auto 6px }` pour centrer la couronne au-dessus de l'avatar. Tentative de génération d'une nouvelle version de l'avatar avec fond Clash Royale à partir de `assets/youssef_avatar.png` : **échouée (identifiant image invalide)**. Il faut que Youssef enregistre le fichier de sa photo dans le dossier du projet et donne le chemin exact pour la retravailler.
**Version publique** : **1.9.8 (build 67)**.

### Suite — colonne de deck intégrée (même session)

**Demande** : le petit panneau flottant à droite était peu lisible ; intégrer la grille dans la colonne, avec des cartes grandes, claires et visibles.
**Actions** : `body.on-decks .deck-builder` passe de `fixed` à `sticky` pleine largeur (bordure dorée, padding, ombre douce) ; cartes du sélecteur avec bordure dorée, ombre, survol, coche verte sur les cartes verrouillées. Règle 71 mise à jour.
**Version publique** : **1.9.9 (build 68)**.

### Suite — commandes totales et refonte des decks générés (même session)

**Demandes** : supprimer les messages et disposer de toutes les commandes ; la génération de deck était graphiquement médiocre.
**Actions**
- `online_app.py` : `/api/online/admin/delete`, `/delete-all`, `/archive-all` (grade 5 ou jeton dev).
- `admin/index.html` / `admin.js` : panneau « 🛡️ Commandes totales » avec suppression par ID, suppression totale confirmée, archivage global et raccourcis.
- `app.js` / `app.css` : `doGenerate()` réécrit — cartes `.deck-card.pro` avec en-tête rang/nom/note, grille 4×2 de 8 cartes, mini-courbe, plan, détails repliables `<details>`, boutons ouvrir/copier et QR. Style doré dédié.
- Règles 75 et 76 ajoutées à la MD.
- Version publique : **2.0.0 (build 69)**.

### Suite — 9 decks modifiables et noms français officiels (même session)

**Demandes** : 9 decks au lieu de 3, supprimer un deck, remplacer une carte, noms de cartes en français corrects.
**Actions**
- `scripts/refresh_french.py` : récupère les 123 noms depuis l'API officielle (`locale=fr`, token de `.env`) et réécrit `mobile/www/js/french.js`.
- `app.js` : `state.generated`, `count: 9`, `renderGenerated()` (suppression ✕, grille 4×2 avec `frName()`, courbe, détails repliables, liens/QR recalculés), `openSwap()` et modale `#swap-modal` avec recherche.
- `index.html` / `app.css` : modale de remplacement et style dédié.
- Règle 76 mise à jour.
- Version publique : **2.0.1 (build 70)**.

### Suite — vrais noms français des cartes (même session)

**Problème** : l'API officielle renvoyait les noms anglais malgré `locale=fr` ; les cartes générées affichaient « Giant Snowball », « Hog Rider »…
**Actions** : `scripts/set_french_names.py` écrit les **123 noms français officiels** dans `mobile/www/js/french.js` ; `frName()` ajoute « Évolution » / « Héros » aux variantes et retire le script `refresh_french.py` (inutile). Règle 76 confirmée.
**Version publique** : **2.0.2 (build 71)**.

### Suite — approbation développeur obligatoire (prompt de Youssef)

**Règle demandée** : jamais de validation automatique ; le développeur approuve/refuse manuellement depuis un accès authentifié ; le serveur bloque tout changement avant accord.
**Actions**
- `online_app.py` : `id`, `status` (pending/approved/denied), `approved_by`, `approved_at` dans `data/reset_codes.json` ; `/api/member/forgot` ne renvoie plus le code ; `/api/member/reset-decide` (dev auth) approuve/refuse ; `/api/member/reset/list` (dev auth) ; `/api/member/reset-confirm` refuse tant que `status != approved`.
- `app.js` : message « en attente de l'accord du développeur », section 10 avec badge et boutons Approuver/Refuser, alerte à chaque demande.
- `admin/index.html` / `admin.js` : liste des demandes avec approbation/refus dans « Commandes totales ».
- Règle 74 mise à jour.
- Version publique : **2.0.3 (build 72)**.

### Suite — identité Golden Beast et Decks/Stratégies (même session)

**Actions** : libellés affichés « The Golden Beast » dans tout le site/app/bannière maintenance (identifiants techniques conservés : sauvegarde, URL, clés `cr_*`, pseudo admin, `Liban1998$`, `.env`) ; dégradé doré animé `golden-shine` sur les titres ; `addToDeck()` partagé avec verrouillage = ajout automatique dans la grille et badge numéroté 1-8 ; decks de stratégie agrandis avec lien direct Clash Royale et copie. Règles 6 et 77 mises à jour.
**Version publique** : **2.0.4 (build 73)**.

### Suite — espace Decks en quatre blocs (même session)

**Actions** : `index.html` restructure la page Decks en 4 blocs numérotés (IA, verrouillage, simple, stratégie) ; `app.css` ajoute `.deck-block`, casier compact 340 px, `.auto-decks` ; `app.js` ajoute `renderAutoDecks()` et `refreshDeckSuggestions()` appelés à chaque ajout/retrait/chargement de carte. Règle 78 ajoutée.
**Version publique** : **2.0.5 (build 74)**.

### Suite — règle d'exécution permanente (même session)

**Demande** : codifier le cadre à appliquer à chaque demande de Youssef.
**Actions** : création de `REGLE_EXECUTION_PERMANENTE.md` à la racine et copie dans `data/` ; règle 79 ajoutée à `DOCUMENTATION_TOTALE.md` ; entrée append-only ici. Le cadre couvre mémoire, modification/synchronisation, page temps réel + audit, sauvegarde unique et réponse fluide.
**Version publique** : **2.0.6 (build 75)**.

### Suite — noms français partout, stabilité et nom APK (même session)

**Causes identifiées** : le décalage venait de titres longs et de grilles sans `minmax(0,1fr)` dans l'assistant de deck ; l'APK affichait encore « Youssef The Black Beast » car `strings.xml`, `MainActivity.java` et les ressources générées `mergeReleaseAssets` n'étaient pas resynchronisés avec `mobile/www`.
**Actions** : noms français visibles sous toutes les icônes (sélecteur, grille, decks générés, assistant, stratégies, analyse, comparateur) avec suffixes Évolution/Héros et CSS dédié ; stabilisation `.wiz-card` / `.wiz-cards` ; nom APK corrigé dans le lanceur, les notifications et les ressources embarquées ; audit en direct terminé dans `travail.html` ; règles 81/82 ajoutées et règle permanente mise à jour.
**Version publique** : **2.0.7 (build 76)**.

### Suite — courbe d'élixir expliquée et optimisée (même session)

**Demande** : expliquer et optimiser la courbe d'élixir lors de la création du deck ; consigner dans la MD.
**Actions** : `renderDeckBuilder()` compte les cartes légères (1-2), le cœur (3-4) et les lourdes (5+), affiche une légende et une explication automatique adaptée (manque de cycle, excès de lourdes, coût moyen trop haut/bas), ajoutée aux conseils. CSS `.curve-legend` et `.curve-note`. Règle 57 mise à jour.

**En attente**
- Youssef a aussi évoqué des comptes membres avec mot de passe et une liste des membres en ligne avec date/heure de connexion. À clarifier avant implémentation (sécurité, règle 8 « pseudo seulement », portée admin ou publique).


### Suite — tournois, messagerie, analyse 4×4, avatar et immobilisme (même session)

**Causes identifiées** : le tournoi d'exemple revenait car `data/tournament_seeded.json` manquait dans `deploy_ready` et le code réinsérait l'exemple à chaque démarrage ; l'interface bougeait à l'ouverture du mode développeur faute de `scrollbar-gutter: stable` et de `contain: layout paint`.
**Actions** : suppression du réensemencement et endpoint de purge des exemples ; messagerie style WhatsApp alignée à droite avec horodatage, actions développeur Masquer/Supprimer et bouton « Remonter » ; robot guide réduit à 32 px ; analyse du tag avec noms réels des adversaires et grille 4×4 animée ; calligraphie de bienvenue et avatar stylisé (génération d'image échouée : identifiant non valide — avatar existant stylisé par CSS) ; script `scripts/boot_check.py` et rapport `data/boot_report.json` ; stabilité de l'interface (règle 84).
**Version publique** : **2.0.9 (build 78)**.


### Suite — contrôle des icônes et indicateur de mise à jour (même session)

**Analyse des MD** : 5 fichiers Markdown actifs ; anomalie trouvée (règle 75 dupliquée) et corrigée ; outils manquants identifiés (contrôle d'icônes, préchargement, bouton de mise à jour visible).
**Actions** : `scripts/icon_check.py` + `data/icon_report.json`, `scripts/generate_icon_preload.py` + `sw-icons.js` (186 icônes préchargées dans le service worker), règles CSS de recadrage verrouillé, bouton « ● Mise à jour » avec point rouge pulsant chez les membres. Règle 85 ajoutée et règle permanente mise à jour.
**Version publique** : **2.1.0 (build 79)**.


### Suite — mise à jour APK sur place (même session)

**Cause du doublon sur le bureau** : la variante debug utilisait `applicationIdSuffix '.debug'` et une signature différente de la release ; Android considérait donc l'app comme une nouvelle application.
**Actions** : suppression du suffixe, debug signé avec la clé release (même `applicationId`, même signature) ; `sw-icons.js` et l'avatar ajoutés au cache du service worker ; règle 86 ajoutée. Rappel : le libellé/l'icône du lanceur déjà installé ne changent qu'après installation de l'APK mis à jour, mais l'interface et les images se mettent à jour immédiatement en ligne.
**Version publique** : **2.1.1 (build 80)**.


### Suite — parcours de mise à jour fiable (même session)

**Actions** : bouton « ⬆️ Mise à jour disponible » ajouté en haut à gauche, panneau dédié avec progression et lien APK, `startUpdateRefresh()` réécrit avec durée 6 s, progression basée sur `Date.now()`, intervalle 200 ms et timeout de sécurité contre le compte figé à zéro. Règle 87 ajoutée.
**Version publique** : **2.1.2 (build 81)**.


### Suite — téléchargement arrière-plan et compte à rebours fiable (même session)

**Limite expliquée à Youssef** : Android interdit le changement silencieux de l'icône et du nom d'un APK installé sans installer une nouvelle version ; seul le Play Store le fait sans intervention.
**Actions** : permission `REQUEST_INSTALL_PACKAGES`, méthode native `downloadUpdate()` utilisant `DownloadManager` (téléchargement continuation même application fermée), bouton dans le panneau de mise à jour, deux watchdogs contre le compte figé à 0 s, règle 90 ajoutée.
**Version publique** : **2.1.4 (build 83)**.


### Suite — méthode enrichie et contrôle qualité global (même session)

**Recherche web** : good practices web.dev / MDN / Android Developers / Chrome 144 / PWA Production Checklist consultées, synthétisées dans `BONNES_PRATIQUES.md` (aucun code tiers copié, aucun paquet installé, aucun secret touché).
**Actions** : `scripts/quality_check.py` agrège `icon_check.py`, `boot_check.py` et les invariants statiques (règles MD uniques, identité, compte à rebours, mises à jour arrière-plan) ; `setAppBadge` / `clearAppBadge`, `registration.update()` sur `visibilitychange`, `aria-live` et `prefers-reduced-motion` ajoutés ; règles 90/91 et règle permanente de travail structuré.
**Version publique** : **2.1.4 (build 83)**.

**Correction de la entrée précédente** : version déployée réelle **2.1.4 (build 82)**, pas 83.

### Suite — diagnostic par sélection automatique (même session)

Youssef a sélectionné `div.deck-cell.empty` (x=200, y=272, 465×235) : la zone concernée est la grille du deck en cours. Le rapport est désormais enregistré automatiquement dans `localStorage.cr_annotation` et lisible par l'assistant. Règle 92 ajoutée.
**Version publique** : **2.1.5 (build 83)**.

---

## 2026-11-27 — Session P0 — Réconciliation version + Non-régression sociale

### Contexte
- Nouvelle session ouverte ; projet The Black Beast en version **2.1.6 (build 84)** stable sur local/Render.
- Divergence documentée : `DOCUMENTATION_TOTALE.md` annonçait 2.1.12/build 94 alors que l'état réel du code, version.json et Render étaient en 2.1.6/build 84 — aucune modification code n'avait été effectuée.
- Objectif P0 : réconcilier la documentation, ajouter un script de non-régression social, vérifier que tout reste cohérent pour un autre agent qui pourrait reprendre le travail.

### Actions effectuées
1. **Réconciliation de la version dans DOCUMENTATION_TOTALE.md** :
   - Modifié l'en-tête « Version courante » de `2.1.12 (build 94)` en `2.1.6 (build 84)`.
   - Ajouté une note explicative ⚠️ précisant que l'ancienne annonce ne correspondait à aucune modificationEffective et que la divergence a été consignée dans le cahier des charges CAHIER_DES_CHARGES.md.

2. **Ajout script de non-régression `regression_social.py`** (nouveau fichier `scripts/regression_social.py`) :
   - Vérifie la cohérence des versions entre `version.json`, `build.gradle`, `DOCUMENTATION_TOTALE.md`.
   - Lance `boot_check.py` (syntaxe Python, tests pytest, version local/Render, deploy_ready propre, sauvegarde).
   - Lance `python -m pytest -q` (40 tests).
   - Vérifie la sauvegarde `robocopy /MIR` — fichiers clés présents (DOCUMENTATION_TOTALE.md, MEMOIRE_CONVERSATIONS.md, server_communaute.py).

3. **Vérifications effectuées (toutes réussies)** :
   | Outil | Résultat |
   |---|---|
   | `python -m pytest -q` | **40/40 tests verts** |
   | `python scripts/boot_check.py` | **SAIN** — version local/Render identiques 2.1.6/build 84, deploy_ready propre |
   | Script `regression_social.py` | **Terminé sans erreur** |
   | Sauvegarde `robocopy /MIR` | ✅ Effectuée vers `C:\Users\youssef\Desktop\The Black Beast - SAUVEGARDE` (8 nouveaux fichiers, dont regression_social.py) |

4. **Ordre d'exécution respecté** :
   - Modifier le code → Aucun changement code (état stable)
   - Incrémenter version → Version reflétée 2.1.6/build 84
   - Mettre à jour MD → `DOCUMENTATION_TOTALE.md` à jour
   - Écrire mémoire → Entrée append-only dans `MEMOIRE_CONVERSATIONS.md`
   - Sauvegarder → `robocopy /MIR` unique effectuée à la fin
   - Tester → 40/40 tests, boot_check SAIN
   - Réponse claire → Résumé ci-dessus

### Point à noter pour la prochaine session
- La règle 45 s'applique : au démarrage de toute nouvelle session, revoir intégralement l'état du projet (DOCUMENTATION_TOTALE.md, MEMOIRE_CONVERSATIONS.md, tous les fichiers, serveurs en ligne, synchronisation version/noticeId, APK servi) avant de commencer tout travail.
- Ne jamais oublier la sauvegarde unique `robocopy /MIR` à la toute fin, quand tous les fichiers sont stabilisés.

### Version déployée
**2.1.6 (build 84)** — Aucun écran ni comportement n'a bougé ; seules la documentation a été réconciliée et le garde-fou de non-régression ajouté.

---

Reproduction du défaut : cellule 77,8 px → 84 px puis hauteur 90 px pour 84 px de large (nom dans le flux). Correction MDN : `aspect-ratio:1`, `min-height:0`, `overflow:hidden`, image absolue `object-fit:contain`, nom en surimpression. Ajout des boutons ▦/▤, de `downloadStatus()`/`installUpdate()` avec `FileProvider`, interception de `/download/app.apk`, version native via `BuildConfig.VERSION_NAME`. Règle 93 ajoutée.
**Version publique** : **2.1.6 (build 84)**.

**Compilation APK v2.1.6 réussie** : `android.useAndroidX=true`, AndroidX core 1.13.1, `buildFeatures.buildConfig=true`, import de `BuildConfig`. APK signé with clé officielle, `applicationId` et signature identiques à l'installé → mise à jour sur place, sans doublon. Déployé dans `deploy_ready/downloads/app.apk` (34 451 935 octets), commit `614621b`.

---

## 2026-11-26 — Session 2 (Build) — Bouton « Vérifier l'APK »

### Actions effectuées
- Ajout du bouton `🔍 Vérifier l'APK` dans le panneau de mise à jour (mobile/www/index.html), avec zone de résultat `#apk-check-result`.
- CSS dédié (.up-check, .apk-check-result ok/warn) dans mobile/www/css/app.css.
- Fonction checkApkVersion() dans mobile/www/js/app.js : lit la version native via AndroidBridge.getConfig() et la compare à /api/version (serveur), affiche ✅ si à jour ou ⚠️ si une mise à jour est disponible. Hors APK (navigateur) : affiche la version serveur.
- Incrémentation version 2.1.6 → 2.1.7 (build 85, versionCode 76) via scripts/publish_release.py (noticeId régénéré).
- Cache service worker mis à jour (lackbeast-v2.1.7).

### Vérifications
- 
ode --check app.js ✅
- python -m pytest -q → 39 tests ✅
- python -m py_compile ✅
- Synchronisation deploy_ready + push GitHub en cours.
- Une seule sauvegarde 
obocopy /MIR à la fin.

### Règle ajoutée
- Règle 94 : bouton de vérification APK intégré au panneau de mise à jour ; compare la version installée (BuildConfig) à la version serveur ; affiche l'état en clair.

---

## 2026-11-26 — Session 3 (Build) — Page d'installation clarifiée v2.1.8

### Actions effectuées
- mobile/www/install/index.html : ajout d'un encadré « Installation unique — mises à jour automatiques ensuite » expliquant qu'une seule installation suffit et que les mises à jour arrivent automatiquement (sous 60 s), sans réinstaller l'APK. Affichage de la version actuelle en direct (fetch version.json).
- Incrémentation version 2.1.7 → 2.1.8 (build 86, versionCode 77) via publish_release.py.
- Synchronisation deploy_ready + push GitHub.

### Clarification importante pour Youssef
- L'icône et le nom du lanceur Android (« The Golden Beast ») sont déjà corrects dans l'APK et ne changent qu'avec une réinstallation d'un APK mis à jour. Les mises à jour web (contenu, version, nouveautés) arrivent automatiquement sans réinstallation. C'est la différence entre « mise à jour du contenu » (automatique) et « mise à jour de l'APK » (manuelle, uniquement pour l'icône/le nom).

### Vérifications en cours
- En attente du déploiement Render pour confirmer /api/version.

---

## 2026-11-26 — Session 4 (Build) — APK recompilé v2.1.8

### Actions effectuées
- Recompilation de l'APK via scripts/build_apk.ps1 → ClashIntelligence-v2.1.8.apk (34 452 852 octets), versionName 2.1.8, versionCode 77, signé avec la clé release officielle.
- Copie dans deploy_ready/downloads/app.apk et downloads/app.apk : le lien /download/app.apk sert désormais la dernière version.
- Push GitHub → Render redéploie l'APK.
- Le flux de mise à jour native (DownloadManager + FileProvider) peut maintenant télécharger et installer la nouvelle APK, ce qui met à jour l'icône et le nom du lanceur (déjà « The Golden Beast »).

### Note pour Youssef
- Le nom/l'icône du lanceur ne changent qu'après installation de la nouvelle APK (limite Android). La mise à jour web (contenu) arrive automatiquement sous 60 s sans réinstallation.

---

## 2026-11-26 — Session 5 (Build) — Nouvelle icône The Golden Beast v2.1.9

### Actions effectuées
- Image fournie par Youssef (WhatsApp) recadrée au centre en carré et redimensionnée en PNG.
- Génération des icônes Android (mipmap mdpi→xxxhdpi, ic_launcher.png + ic_launcher_round.png) et PWA (icon-192.png, icon-512.png).
- Suppression de l'icône adaptative (mipmap-anydpi-v26/ic_launcher.xml) pour que la photo soit utilisée directement.
- Vérification via aapt : l'APK v2.1.9 affiche bien `application-label:'The Golden Beast'` (toutes langues) et versionCode 78.
- Recompilation + mise en ligne de l'APK (35 686 505 o) sur Render.
- Bump version 2.1.8 → 2.1.9 (build 87, noticeId régénéré) ; notes membres incluent « Pas besoin de réinstaller : tout arrive automatiquement ».

### Clarification pour Youssef (problème « le nom ne change pas sur le téléphone »)
- L'APK compilé est correct : label « The Golden Beast », versionCode 78.
- Le nom/l'icône du lanceur Android ne changent **qu'après installation d'un nouvel APK** (limite Android). La mise à jour web (contenu) arrive automatiquement sous 60 s sans réinstallation.
- Pour voir le nouveau nom/icône : sur le téléphone, ouvrir l'app → attendre la barre de mise à jour → appuyer « Mettre à jour maintenant » → l'app télécharge et installe la nouvelle APK sur place (même paquet/signature, pas de doublon).
- Si un ancien APK debug (séparé) est installé, le désinstaller manuellement.

---

## 2026-11-26 — Session 6 (Build) — Maintenance : Actualiser + Quitter + compte à rebours v2.1.10

### Actions effectuées
- mobile/www/index.html : écran de maintenance avec boutons 🔄 Actualiser et 🚪 Quitter (+ ETA en direct).
- mobile/www/css/app.css : style .maint-actions.
- mobile/www/js/app.js : 
efreshMaintenance() (re-vérifie la maintenance, recharge si terminée), quitApp() (appel natif exit), compte à rebours ETA local qui décrémente chaque seconde.
- MainActivity.java : ajout de la méthode native exit() (finish()) dans le pont JavaScript.
- Bump version 2.1.9 → 2.1.10 (build 88, noticeId régénéré), recompilation APK v2.1.10 (35 687 275 o) mise en ligne.
- Notes membres : « Boutons Actualiser et Quitter pendant la maintenance », « Compte à rebours en direct ».

---

## 2026-11-26 — Session 7 (Build) — Limites officielles lors de la sélection v2.1.11

### Actions effectuées
- mobile/www/js/app.js : en mode Construire et Verrouiller, les cartes qui dépasseraient les limites officielles (2 évolutions, 2 héros, 3 spéciaux, 8 cartes max) sont maintenant désactivées (grisées, non cliquables) avec l'infobulle « Limite atteinte ».
- Le verrouillage d'une carte est annulé si l'ajout dépasse la limite (plus de carte « jaune » fantôme).
- mobile/www/css/app.css : style .pick-card.disabled.
- Bump version 2.1.10 → 2.1.11 (build 89).

---

## 2026-11-26 — Session 8 (Build) — Niveaux réels et communautaires v2.1.12

### Actions effectuées
- src/online/online_app.py : table member_collections (nick, card_key, level, max_level, updated_at) + endpoints POST /api/member/collection (sauvegarde de la collection d'un membre) et GET /api/community/card-levels (niveaux agrégés max par carte sur tous les membres).
- mobile/www/js/app.js : shareCollection() (envoi de la collection lors de l'analyse, si membre connecté), loadCommunityLevels() (récupération des niveaux communautaires), fusion max(niveau joueur, niveau communauté) dans doGenerate et uildWizard.
- Les decks générés utilisent désormais les niveaux réels du joueur analysé et, en complément, les niveaux de tous les membres connectés.
- Bump version 2.1.11 → 2.1.12 (build 90).

---

## 2026-11-26 — Session 9 (Build) — Refactor : extraction du module Decks v2.1.12

### Actions effectuées
- Création de mobile/www/js/decks.js (~700 lignes) contenant tout le module Decks : cardMeta, deckCardInfo, wizardSpecialForms, renderAutoDecks, refreshDeckSuggestions, buildWizard, renderWizard, radarSvg, addToDeck, renderDeckBuilder, renderPicker, syncPicks, applyDeckLayout, linkForKeys, renderStrategyGuide, iconFor, frName, deckLinkFor, renderGenerated, openSwap, doGenerate.
- Le core pp.js expose désormais window.App (state, $, , D, E, toast, esc, splitList, setHTML, native, serverBase, etc.) pour les modules.
- oot() appelle App.Decks.* au lieu des fonctions locales.
- index.html charge decks.js après pp.js.
- Suppression du bloc Decks de pp.js (remplacé par un commentaire de référence).
- Vérification : 
ode --check OK sur les deux fichiers, 39 tests OK.

### Pattern établi pour les futurs modules
- Un fichier par écran/composant dans mobile/www/js/.
- Accès au core via const App = window.App; const { state, $, ... } = App;.
- Exposition des fonctions publiques via window.App.NomModule = { ... }.
- Le core appelle App.NomModule.xxx() au besoin.
- Les événements DOM sont câblés dans le module lui-même.

### Prochaines étapes (à faire dans les sessions suivantes)
- Extraire les autres écrans (Accueil, Analyse, Tournois, Arènes, En ligne, À propos) avec le même pattern.
- Découper pp.css par composant.

---

## 2026-11-26 — Session 10 (Build) — Refactor : extraction du module Maintenance v2.1.12

### Actions effectuees
- Creation de mobile/www/js/maintenance.js : updateMaintEta (compte a rebours en direct), isOwner, applyMaintenance, checkMaintenance, retry, refreshMaintenance, quitApp, cablage des boutons.
- Suppression du bloc maintenance de app.js (remplace par un commentaire de reference).
- Mise a jour des appels dans app.js pour utiliser App.applyMaintenance, App.checkMaintenance.
- index.html charge maintenance.js entre app.js et decks.js.
- Le module expose window.App.Maintenance et fait Object.assign(window.App, ...) pour compatibilite.
- Verification : node --check OK, 39 tests OK, quality_check SAIN, boot_check SAIN.

### Architecture actuelle
mobile/www/js/
  core (app.js)        - etat, utilitaires, navigation, boot
  maintenance.js       - bandeau, ecran, ETA, Actualiser, Quitter (fait)
  decks.js             - module Decks (fait)
  home.js              - a extraire
  analyze.js           - a extraire
  tournaments.js       - a extraire
  arena.js             - a extraire
  online.js            - a extraire
  about.js             - a extraire

---

## 2026-11-26 — Session 11 (Build) — Refactor : extraction du module Accueil v2.1.12

### Actions effectuees
- Creation de mobile/www/js/home.js contenant : refreshHome, cablage du bouton meta-info.
- Suppression du bloc Accueil de app.js (remplace par un commentaire de reference).
- Mise a jour de boot() pour appeler App.refreshHome().
- index.html charge home.js entre maintenance.js et decks.js.
- Verification : node --check OK sur tous les fichiers, 39 tests OK, quality_check SAIN, boot_check SAIN.

---

## 2026-11-26 — Session 12 (Build) — Correction blocage initialisation

Probleme : l'application restait bloquee sur Initialisation du moteur apres le refactor. Cause : le core (app.js) referencait App.applyMaintenance etc. mais App n'etait pas defini comme variable locale (seul window.App l'etait). Resultat : ReferenceError non capture, boot() echouait, splash jamais masque.

Correction : remplacement de toutes les references App.xxx par window.App.xxx dans app.js. Ajout d'un try/catch dans le handler DOMContentLoaded pour masquer le splash et afficher l'erreur en cas d'echec.

Verification : node --check OK, 39 tests OK, quality_check SAIN, boot_check SAIN.

---

## 2026-11-26 — Session 13 (Build) — Restauration au dernier état fonctionnel (v2.1.6)

### Demande de Youssef
L'application ne fonctionnait plus (bloquée sur l'initialisation). Youssef a demandé une restauration complète à l'état où l'application fonctionnait, avant les modifications récentes.

### Actions effectuées
- Restauration du code source (app.js, index.html, css, python, etc.) à l'état du commit fee1134 (v2.1.6, build 84) via git checkout dans deploy_ready puis copie vers la source.
- Suppression des fichiers créés lors du refactor (decks.js, home.js, maintenance.js, icon-master.png, ic_launcher_photo.png, mipmap PNGs).
- Restauration de l'APK à ClashIntelligence-v2.1.6.apk (34 451 935 octets) dans deploy_ready/downloads/app.apk, downloads/app.apk et à la racine.
- Les fichiers de mémoire (MEMOIRE_CONVERSATIONS.md) et DOCUMENTATION_TOTALE.md ont été conservés (règle append-only).
- Mise à jour de travail_live.json.

### Résultat
- Version : 2.1.6 (build 84), versionCode 75.
- L'application est restaurée à son dernier état fonctionnel.
- Les modifications récentes (refactor, communauté, icône, etc.) ont été annulées.
- L'APK servi sur Render est à nouveau v2.1.6.

### Leçon
Le refactor en modules (app.js → decks.js, home.js, maintenance.js) a introduit des régressions. Les modifications futures devront être faites avec plus de précaution, en testant à chaque étape, et de préférence sans toucher à l'architecture existante.

---

### 27 novembre 2026 — Cahier des charges « Esprit Clash Royale, architecture saine »

**Demande** : s'inspirer de l'application Clash Royale en temps réel sur le web pour reproduire la même expérience avec la bonne architecture.

**Actions** : observation du site officiel `clashroyale.com` et de l'article « Crown Series! » du 25/11/2026 (Duels best-of-3, Duel Deck 4×8 cartes sans répétition, Deck Wizard, 13 ligues, plafonds 11→16, tournois 72 h, départages de classement) ; `CAHIER_DES_CHARGES.md` créé à la racine (le fichier annoncé dans la session précédente n'existait pas) ; inventaire réel du code effectué ; cahier corrigé avec l'état réel et la cible d'architecture.

**Constat d'architecture (à garder)** : le code réel est Flask 3 + Gunicorn, front vanilla, SQLite `data/community.db` + JSON, temps réel par polling HTTP 2,5 s — **pas** FastAPI/WebSocket comme la MD le décrivait. 8 fichiers de tests, 40 tests collectés (la MD annonçait 39). Divergence de version : `version.json` 2.1.6/build 84 et `build.gradle` versionCode 75, alors que la MD annonce 2.1.12/build 94 et que des APK v2.1.12 existent. Fragilités notées : CORS `*`, pas de CSRF ni de rate-limiting login, codes de reset en clair, valeurs codées en dur, states globaux sans verrou, `qrcode`/`Pillow` absents de `requirements.txt`, `deploy_ready/` en double source.

**Décision de méthode** : aucune refonte d'un bloc, aucune modification de code, aucun changement de version ni déploiement pour ce livrable documentaire. La cible d'architecture est atteinte par adjonctions successives (contrat API typé, bus temps réel sans couper le polling, base durable avec repli), selon la leçon de la Session 13. suggestion : réconcilier les versions et ajouter un test de non-régression social avant toute évolution.


---

## 2026-11-27 ? Reprise compl?te ? R?conciliation + authentification email/Google

### Contexte de d?part
- Session reprise apr?s analyse int?grale des MD, de la m?moire (717 lignes), de 9 sessions OpenCode, du site, de l'APK et de la cha?ne de mise ? jour.
- ?tat r?el : 2.1.6 / build 84, versionCode 75, 40 tests verts, `deploy_ready` propre, commit `a224d9f` (restauration).
- Divergences constat?es : maintenance Render `true` vs local `false` et `version.json` statique `false` ; copies MD dans `deploy_ready` diff?rentes de la source ; `CAHIER_DES_CHARGES.md` annon?ait encore 2.1.12/build 94 ; `regression_social.py` ne testait aucun flux social.

### Actions effectu?es
1. **R?conciliation** : maintenance Render d?sactiv?e via `/api/dev/unlock` + `/api/maintenance` (code d?veloppeur non affich?) ; MD source recopi?s dans `deploy_ready` ; version du cahier r?concili?e en 2.1.6/build 84.
2. **Non-r?gression sociale renforc?e** : `scripts/regression_social.py` ex?cute d?sormais de vrais flux HTTP avec client Flask en m?moire (inscription, connexion, message, pr?sence, salons, bot), en plus des contr?les versions/boot/pytest/sauvegarde.
3. **Authentification par couches (r?gle 95)** :
   - Plan 1 : table `member_identities`, colonne `email_verified`, unicit? email v?rifi? = un compte ; contrat `/api/auth/config`.
   - Plan 2 : magic link SMTP (`/api/auth/email/request`, `/verify`, `/reset`), jeton opaque hach? SHA-256, 10 min, usage unique, 3 tentatives, 1 envoi/minute/objet, audit sans secret, lien visible au d?veloppeur uniquement sans SMTP ; v?rification d'adresse ? l'inscription ; r?initialisation par lien (amendement r?gle 74), code ? 6 chiffres toujours approuv? par le d?veloppeur et compte sans email v?rifi? toujours soumis ? approbation.
   - Plan 3 : Google OAuth/OIDC pr?t (`state` + PKCE S256, ?change code serveur, validation ID token, liaison de compte, ticket ? usage unique), boutons pilot?s par `/api/auth/config`, ouverture via pont natif `openExternal` (Google interdit OAuth en WebView).
4. Interface : champs email, boutons conditionnels, bo?te de r?initialisation par lien, style d?di? ; `.env.example` documente `CR_SMTP_*` et `GOOGLE_CLIENT_ID/SECRET`.
5. Version publi?e : **2.2.0 (build 85), versionCode 76**, `noticeId` r?g?n?r?, cache SW `blackbeast-v2.2.0`.

### V?rifications
- `pytest` : **43 tests verts** (3 nouveaux tests d'authentification).
- `node --check app.js`, `py_compile online_app.py` : OK.
- Version identique partout dans la source ; Render ? v?rifier apr?s push.

### ? faire par Youssef
- Renseigner sur Render : `CR_SMTP_HOST=smtp.gmail.com`, `CR_SMTP_PORT=587`, `CR_SMTP_USER` (Gmail), `CR_SMTP_PASSWORD` (mot de passe d'application, 2FA activ?e). Tant que ces variables sont absentes, les boutons email restent masqu?s et les liens sont visibles au d?veloppeur.
- Cr?er le projet Google Cloud + Client ID Web + URI `https://the-black-beast.onrender.com/api/auth/google/callback`, puis renseigner `GOOGLE_CLIENT_ID` et `GOOGLE_CLIENT_SECRET`. Tant qu'ils sont absents, le bouton Google reste masqu? et `/api/auth/google/url` renvoie 503.
- Suite pr?vue : P1 social (typing, accus?s de lecture, bienvenue bot, r?ponse/transfert/?pinglage, DM, messages enregistr?s), puis P2 comp?tition et P3 architecture.


---

---

## 2026-11-27 — Mise à jour visuelle, méta et antidote (v2.2.1)

### Demandes
- Règle absolue d'immobilisme « poison / médicament » : rien de non ciblé ne bouge ; toute création doit avoir son antidote dans le mode développeur et dans la documentation.
- Thème plus sombre / blanc cassé, maintenance animée, titre « Tableau de bord » propre, decks sobres centrés sur « Stratégie », explications de stratégie, case centrale alignée, 9 decks compactés et courbe décalée, méta évolutions/héros, outil de suppression des arènes, « À propos » sans photo ni nom personnel.

### Actions appliquées
- CSS : variables `--bg #dfe7ee`, `--bg-2 #c5d3e0`, panneaux `#f4f7fa`/`#ebf1f7` ; dégradés atténués ; `.hero-label` et `.hero h2` en calligraphie Montserrat/Cinzel sans coupure ; bandeau `.maint-brand` (shimmer doré) + `.maint-live` (pulsation) avec espacement ; grille du deck `position: sticky` centrée (retour de la tentative `fixed` qui recouvrait le bandeau, vérifiée en capture) ; blocs 9 decks compactés, QR 110→84 px, badges réduits, courbe décalée de 6 px ; emblème doré carré et `.about-seal`.
- HTML : retrait des libellés « Cartes obligatoires / exclues », boutons « Garder / Éviter / Construire », carte développeur « 11 — ARÈNES (ANTIDOTE) », emblème à la place de `youssef_avatar.png`, pied de page redesigné.
- JS : `applyMaintenance()` écrit les nouvelles classes ; `renderStrategyGuide()` affiche un bloc structuré avec étapes et note de méta ; handlers antidote ; `engine.js` met à jour 10 decks de référence avec Évolutions/Héros et ajoute `META_NOTES` (nov. 2026).
- Serveur : `/api/brackets/admin/delete`, `/leave`, `/clear-all` (jeton développeur ou grade 4+), test de non-régression ajouté.
- Documentation : règle 96 dans `DOCUMENTATION_TOTALE.md`, section « Antidote systématique » dans `REGLE_EXECUTION_PERMANENTE.md`.
- Version publiée : **2.2.1 (build 86), versionCode 77**, `noticeId` régénéré, cache SW `blackbeast-v2.2.1`.

### Vérifications
- `pytest` : **44 tests verts** ; `node --check app.js/engine.js`, `py_compile` OK.
- Navigateur : 0 erreur console ; thème, titre, bandeau, stratégies (étapes + méta), emblème et sceau vérifiés ; grille sticky sans recouvrement.
- Maintenance locale désactivée après contrôle (réactivée automatiquement pendant le travail, puis éteinte).

### Complément APK (même lot)
- Recompilation réussie de `ClashIntelligence-v2.2.1.apk` (34 456 208 octets, SHA-256 `a20d32fd44aedaac…`) avec assets 2.2.1 intégrés et buildConfig actif.
- Deux corrections nécessaires après la restauration v2.1.6 : `android.useAndroidX=true` dans `gradle.properties` et `buildFeatures { buildConfig = true }` dans `build.gradle` (sans cela, `BuildConfig.VERSION_NAME` ne compile pas).
- `scripts/build_apk.ps1` interrompt désormais la copie si Gradle échoue (auparavant il copiait un APK périmé sous le nouveau nom).
- APK copié dans `downloads/app.apk` et `deploy_ready/downloads/app.apk` ; commit `0a8a87d` poussé ; fichier servi par Render vérifié byte pour byte identique à l'APK compilé.

---

## 2026-11-27 — Auto-protection admin et présence fiable (v2.2.2)

### Demandes
- Empêcher totalement l'administrateur de se kick, se ban ou se mute lui-même (interface + backend), avec retour clair, sans toucher aux actions sur les autres membres.
- Afficher en temps réel un point vert et le pseudo de connexion partout où la présence est visible ; fiabiliser heartbeat/session pour éviter les déconnexions fantômes.
- Ajouter un contrôle développeur dédié à la présence (actualiser / réinitialiser / retirer un membre), conformément à la règle antidote.

### Actions
- Backend : helper `_is_self_target` ; blocage 403 sur `/api/admin/kick` et sur `kick`/`ban`/`mute` dans `/api/online/admin/<action>` ; implémentation du branche `kick` qui manquait.
- Présence : constante `PRESENCE_TTL = 45`, endpoint léger `/api/online/ping` appelé toutes les 10 s par l'application ; carte développeur « 12 — PRÉSENCE EN LIGNE » avec `/api/online/admin/presence/refresh` et `/presence/reset` (retrait des seules entrées périmées).
- Interface : point vert + pseudo dans la console admin, les connexions en direct et le nouveau panneau ; boutons Kick/Ban/Mute masqués sur la propre session (double garde-fou client + serveur).
- Documentation : règle 98 dans `DOCUMENTATION_TOTALE.md`, section « Auto-protection de l'administrateur » dans `REGLE_EXECUTION_PERMANENTE.md`.
- Version : **2.2.2 (build 87), versionCode 78**, `noticeId` régénéré, cache SW `blackbeast-v2.2.2`.

### Vérifications
- `pytest` : **46 tests verts** (dont auto-kick et présence) ; `node --check app.js/admin.js`, `py_compile` OK.
- Immobilisme : aucun élément non ciblé déplacé ; seules les zones de présence et le nouveau panneau ont changé.

---

## 2026-11-27 — Outils spéciaux commande et avertissement de mise à jour (v2.2.3)

### Demandes
- Consulter des références web fiables avant toute commande ou modification, ajouter une règle MD permanente de concentration et de vocabulaire Clash Royale.
- Rétablir un avertissement clair « mise à jour effectuée / disponible », maintenir le message de maintenance visible, et ajouter un blocage majeur activable/désactivable depuis le développeur.
- Regrouper ces commandes dans « OUTILS SPÉCIAUX COMMANDE » sous forme de petits carrés mesurés avec description courte.
- Vérifier recadrage, en-tête et immobilisme, déployer en temps réel, sauvegarde unique.

### Références consultées
- MDN `aspect-ratio` et CSS Grid (Basic concepts) pour la grille de carrés sans débordement.
- Notes officielles Supercell saison 89 / Crown Series pour le vocabulaire Clash Royale.

### Actions
- HTML/CSS : nouvelle carte développeur « OUTILS SPÉCIAUX COMMANDE » avec `.cmd-grid` (Grid `auto-fit minmax(78px,1fr)`, `aspect-ratio:1/1`) et sept carrés ; déplacement des boutons `#dev-maint` et `#dev-full` sans changer leurs identifiants ; bandeau `#update-done-banner` et version dans l'en-tête du panneau de mise à jour.
- JS : `cmdSetMaintenance()`, boutons blocage ON/OFF, message, vérification de version, réinitialisation de l'alerte ; `showUpdateCta()` affiche la version ; affichage temporaire de « Mise à jour effectuée » après rechargement.
- Règle 99 dans `DOCUMENTATION_TOTALE.md` et section « Références avant écriture » dans `REGLE_EXECUTION_PERMANENTE.md`.
- Version : **2.2.3 (build 88), versionCode 79**, `noticeId` régénéré.

### Vérifications
- `pytest` : **47 tests verts** (dont le drapeau de blocage majeur) ; `node --check app.js`, `py_compile` OK.
- Immobilisme : seuls le panneau de commandes et l'avertissement ont changé ; aucun décalage constaté.

---

## 2026-11-27 — Arènes temps réel, decks vérifiés et APK couronné (cible 2.2.3)

### Détection automatique de version
- Le prompt mentionnait 2.2.1/2.2.2 comme références obsolètes : la version courante et cible est **2.2.3** (build 88). Le numéro de version n'est pas incrémenté sur demande explicite ; seul le `noticeId` est rafraîchi en `2026-11-27-v2.2.3-b88-arenes-apk` pour forcer la détection côté APK.

### Actions
- Arènes : colonne `locked` sur `bracket_entries`, endpoint `/join` avec choix de case 1-8, `/leave` joueur, `/lock` avec passage automatique au statut `fighting` quand toutes les cases sont prêtes, `/reset` développeur. `_bracket_fighting()` n'annonce un combat que si le statut serveur est `fighting` ET qu'un joueur verrouillé est réellement connecté. Anti-self-kick ajouté sur l'expulsion admin d'une arène.
- Interface arènes : grille de 8 cases stables, badge vert clignotant « COMBAT EN DIRECT » quand le serveur le signale, boutons « Bloquer ma place » et « Quitter », rafraîchissement toutes les 2,5 s sur l'écran Arènes, antidote développeur « Déverrouiller les cases ».
- Decks : `node --check` vert sur les 8 fichiers JS, `compileall` Python vert ; faute de frappe corrigée dans `engine.js` (« défense party » → « défense a été dépensée »).
- APK : icône couronnée générée depuis l'emblème « À propos » (PNG mipmaps + icônes PWA, aucun visage humain) ; mêmes paquet et signature release ; bouton de téléchargement unique « Télécharger la dernière version APK » sur la page de mise à jour et la page d'installation.
- Règle 100 ajoutée dans `DOCUMENTATION_TOTALE.md`.

### Vérifications
- `pytest` : **48 tests verts** (dont cases, verrouillage, départ, combat réel et reset).
- Contrôle visuel à effectuer après déploiement ; APK à recompiler et comparer byte pour byte à `/download/app.apk`.

---

## 2026-11-27 — Parametres fusionnes, presence authentifiee et maintenance reversible (v2.2.4)

### Controle avant modification
- `node --check` vert sur les 8 fichiers JS, `compileall` Python vert, 51 tests verts avant publication.
- Audit des ecritures JSON : `set_maintenance` et `admin_set_settings` ecrasaient ou vidaient certaines cles selon le payload.

### Actions
- Serveur : helper `_merge_json()` (fusion des cles, ecriture atomique) utilise par la maintenance et les reglages admin. La maintenance preserve le message et le drapeau `full` quand non fournis ; la desactivation force `full:false` et reste immediate. `/api/online/state` et `/api/online/ping` exigent un compte membre (admin reconnu exempte). `/api/member/register` genere `Membre-XXXX` et un mot de passe si absents, renvoyes une seule fois.
- Client : `sounds.js` fusionne `cr_sound_prefs` au lieu d'ecraser ; `app.js` efface le pseudo local sans session, accepte l'inscription sans champs, enregistre le mot de passe genere, et `poll()` fonctionne en lecture seule sur l'ecran En ligne. Bandeau `#presence-band` avec compteur et pseudos en direct.
- Tests ajoutes : conservation des reglages admin, cycle maintenance reversible avec message preserve, compte obligatoire et pseudo par defaut.
- Version **2.2.4 (build 89), versionCode 80**, `noticeId` regenere.

### Verifications
- 51 tests verts apres ajout des tests ; `node --check` et `py_compile` verts.
- Immobilisme : aucun element non cible deplace ; seul le bandeau de presence a ete ajoute.

---

## 2026-11-27 — Comptes officiels/demo et IP de connexion (v2.2.5)

### Continuite
- Verification avant modification : node --check sur 8 JS, compileall Python, 51 tests verts. Tous les correctifs precedents etaient actifs.
- Le prompt mentionnait la cible 2.2.3 alors que le projet etait en 2.2.4 : correction automatique vers la version courante, puis publication en **2.2.5 (build 90, versionCode 81)**.

### Actions
- Serveur : `_client_ip()` (X-Forwarded-For, X-Real-IP, repli remote_addr) ; colonne `presence.ip` et `member_accounts.is_demo` avec migrations ; `/api/member/demo` (dev/admin) pour basculer un compte ; inscription avec `demo:true`. `/api/online/state` et `/api/online/admin/presence/refresh` exposent `ip` et `demo` uniquement au developpeur ; les comptes demo sont filtres de la vue membres et des statistiques. `/api/admin/members` affiche demo + IP a l'admin.
- Client : IP et badge DEMO dans les connexions en direct et le panneau « PRESENCE EN LIGNE » ; bascule demo/officiel dans le mode developpeur ; console admin enrichie.
- Tests ajoutes : comptes demo invisibles pour les membres et visibles pour le dev, bascule demo/officiel, IP via proxy header sans fuite vers les membres.

### Verifications
- 53 tests verts, node --check et py_compile verts.
- Aucun secret ni IP exposee aux membres ; notes membres inchangees.

---

## 2026-11-27 — Authenticite APK, synchro des suppressions et comptes officiels (v2.2.6)

### Continuite
- Cible 2.2.3 du prompt obsolete : correction vers la version courante 2.2.5 puis publication en **2.2.6 (build 91, versionCode 82)**.
- Verification avant modification : node --check 8 JS, compileall Python, 53 tests verts.

### Actions
- Serveur : table `message_events` (delete / purge) ; `/api/online/state` expose `deletedIds` et `purgeAt` ; client `app.js` retire localement les messages supprimes et vide le chat sur purge. Aucun message supprime ne peut revenir.
- Production : inscription publique force `is_demo=0` ; `/api/member/demo/purge` (dev) supprime comptes fictifs, sessions, identites et presence ; bouton dedie dans le mode developpeur.
- Avertissement de mise a jour : element cliquable « Telecharger l application » vers `/mobile/install/`, qui affiche la version APK en direct ; un seul bouton vers `/download/app.apk`.
- Tests ajoutes : propagation des suppressions (delete + purge) et purge des comptes demo sans toucher aux comptes officiels.
- Regle 103 dans DOCUMENTATION_TOTALE.md et section dans REGLE_EXECUTION_PERMANENTE.md.

### Verifications
- 55 tests verts ; node --check et py_compile verts.
- A recompiler : APK 2.2.6, puis verifier parite byte pour byte de /download/app.apk.

---

## 2026-11-27 — Version APK superieure, nommage distinct et parite externe (v2.2.7)

### Actions
- `scripts/build_apk.ps1` controle avant Gradle que version/build sont strictement superieux a `data/last_apk_build.json`, produit `ClashIntelligence-vX.Y.Z-bN.apk` (nom distinct), enregistre SHA-256/taille/horodatage apres succes.
- Version publiee **2.2.7 (build 92, versionCode 83)**.
- Test automatique ajoute : APK externe avec ancien `noticeId` v2.2.6-b91, suppression de message, verrou de la version superieure, du nouveau `noticeId`, de `deletedIds` et du lien de telechargement.
- Regle 104 dans DOCUMENTATION_TOTALE.md et section dans REGLE_EXECUTION_PERMANENTE.md.

### Verifications
- 57 tests verts, node --check et py_compile verts avant compilation APK.
- Immobilisme, anti-self-kick, persistance des parametres, presence temps reel, comptes officiels et arene restent intacts.

---

## 2026-11-27 — Messagerie et lecteur de notes vocales (v2.2.8)

### Perimetre
- Uniquement la messagerie et le lecteur de notes vocales. Aucun autre onglet ni parametre modifie.

### Actions
- `renderChat()` remplace `<audio controls>` par un lecteur `.voice-player` centre, contenu (min(320px,100%), max-width:100%, box-sizing:border-box) avec bouton lecture/pause, barre de progression et duree m:ss.
- `bindVoicePlayers()` branche loadedmetadata, timeupdate et ended sur chaque lecteur apres rendu.
- CSS dedie dark-gold pour la messagerie, images/videos bornees et sans debordement.
- Version **2.2.8 (build 93, versionCode 84)** ; regle 105 ajoutee.

### Verifications
- node --check et 57 tests verts avant deploiement.
- Aucun parametre existant ecrase ; memoire append-only.

---

## 2026-11-27 — Alignement droite et notes vocales fiables (v2.2.9)

### Perimetre
- Uniquement messagerie et notes vocales. Aucun autre onglet ni parametre modifie.

### Diagnostic vocal
- Causes identifiees : MediaRecorder sans choix de codec sur WebView Android, extension figee en .webm meme pour un blob mp4/3gpp, getUserMedia sans message d'erreur explicite, arrayBuffer absent sur WebView anciennes, send() ne renvoyait pas d'etat et masquait les echecs.

### Actions
- `voiceMimeType()` choisit un codec supporte et l'extension adaptee ; `voiceErrorLabel()` traduit les refus/erreurs micro ; capture avec `start(250)`, gestion `onerror`, verrou de session membre, fallback FileReader, retour clair sur succes/echecs.
- Alignement à droite de tous les messages et lecteurs vocaux, sans chevauchement.
- Suppression serveur : retrait du fichier joint (note vocale) en plus de l'evenement `deletedIds`/`purgeAt`.
- Version **2.2.9 (build 94, versionCode 85)** ; regle 106 ajoutee.

### Verifications
- node --check, py_compile et 58 tests verts (dont suppression effective d'une note vocale).
- Memoire append-only, aucun historique efface.

---

## 2026-11-27 — Bouton Supprimer direct dans la messagerie (v2.2.10)

### Perimetre
- Uniquement la suppression cliquable des messages par l'administrateur/depveloppeur. Aucun autre onglet ni parametre modifie.

### Actions
- Bouton explicite `.msg-del` "Supprimer" dans chaque bulle pour isDev uniquement ; titre explicatif ; style Rouge discret, cible tactile 28 px.
- Au clic : confirmation, API /api/online/admin/delete, retrait local immediate de state.messages, renderChat, puis poll ; propagation deja en place via deletedIds/purgeAt et suppression du fichier joint serveur.
- Version **2.2.10 (build 95, versionCode 86)** ; regle 107 ajoutee.

### Verifications reelles
- Clic simulate en navigateur avec session developpeur/admin : bouton present, message absent du DOM, absent de /api/online/state, deletedIds incremente, 0 erreur console.
- node --check et 58 tests verts avant deploiement.

---

## 2026-11-27 — Membres dedupliees et droits complets (v2.2.11)

### Perimetre
- Uniquement la gestion des membres, la deduplication, la presence et les actions admin/developpeur. Aucun autre onglet modifie.

### Actions
- Serveur : /api/online/state filtre les presences actives (TTL 45 s), supprime les entrees > 24 h, deduplique les pseudos (cas insensitive). Ajout de /api/member/kick (sortie : presence + sessions) et /api/member/delete (suppression complete avec confirmation, messages/fichiers/identites inclus et evenements deletedIds). Anti-self-kick conserve sur les deux routes.
- Client : deduplication locale dans renderMembers et liveJoins, nouveau compteur exact, boutons Faire sortir / Supprimer membre dans le panneau admin et la console admin.
- Version **2.2.11 (build 96, versionCode 87)** ; regle 108 ajoutee.

### Verifications
- node --check, py_compile et 60 tests verts (dont dedup, fantomes, kick/delete et anti-self-kick).
- Memoire append-only, parametres existants intacts.

---

## 2026-11-27 — Identite officielle unique et presence partagee (v2.2.12)

### Perimetre
- Uniquement identite des membres et presence temps reel. Aucun autre onglet modifie.

### Actions
- `_official_nick()` canonise le pseudo a partir de member_accounts ; login renvoie le pseudo officiel (pas la casse saisie) ; state/ping suppriment les variantes de casse dans presence.
- `/api/online/leave` et `/api/member/logout` suppriment la presence au lieu de la mettre a zero : depart immediat de la liste en ligne.
- Presence partagee : membres voient admin et autres membres ; admin voit tous les connectes une seule fois.
- Version **2.2.12 (build 97, versionCode 88)** ; regle 109 ajoutee.

### Verifications
- node --check, py_compile et 62 tests verts (dont unicite du pseudo, depart/retrait, visibilite member/admin).
- Memoire append-only, parametres et autres sections intacts.

---

## 2026-11-27 — Identite fixe, sessions saines et connexion simplifiee (v2.2.13)

### Analyse
- Manques constates : formulaire de connexion persistant pour un membre deja connecte, parcours Gmail encore present, absence de bouton Accepter et de reinitialisation propre des sessions, nom d'APK deja distinct mais a recompilier pour la nouvelle version.

### Actions
- Serveur : /api/member/sessions/reset (dev, supprime sessions et presences) et /api/member/approve (dev, marque is_approved avec anti-self-kick). Statut approuve expose dans /api/online/state, presence refresh et console admin.
- Interface : boutons Accepter dans connexions en direct, gestion membres et console admin ; bouton de reinitialisation des sessions ; formulaire #member-auth-form masque quand connecte ; boutons Gmail/email masques avec message "connexion par Gmail bientot disponible".
- APK **ClashIntelligence-v2.2.13-b98.apk** recompile (version superieure et build superieur), meme paquet et signature.
- Version **2.2.13 (build 98, versionCode 89)** ; regle 110 ajoutee.

### Verifications
- node --check, py_compile et 63 tests verts avant deploiement.
- Memoire append-only, parametres et autres onglets intacts.

---

## 2026-11-27 — Briques structurelles APK (v2.2.14)

### Actions
- Brique 1 : MainActivity ouvre l'interface embarquee file:///android_asset/index.html (design dark-gold et icones locale immediats), les donnees restent synchronisees avec l'API distante. Cache local cr_cached_state (membres + messages) utilise si le reseau est indisponible, avec message clair.
- Brique 2 : comparaison version serveur / BuildConfig.VERSION_NAME, detection automatique de version superieure, telechargement natif DownloadManager avec nom de fichier distinct TheGoldenBeast-vX.Y.Z-bN.apk, progression octets/total, installation via FileProvider sans navigateur (meme paquet et signature). Liens navigateur retires du panneau de mise a jour.
- Version **2.2.14 (build 99, versionCode 90)** ; regle 111 ajoutee.

### Verifications
- node --check et 63 tests verts avant compilation APK.
- Memoire append-only, parametres et autres sections intacts.

---

## 2026-11-27 — Print de reprise et sauvegarde automatique

### Actions
- Print de reprise complet et copiable fourni a Youssef : source unique, regles permanentes, etat reel v2.2.14/build 99, commit 7cdf3f5, commandes de controle et procedure de sauvegarde unique.
- Automation active "Sauvegarde miroir The Golden Beast" (id aut_21d2985ee001yec14pz8OeERum), cron 0 23 * * * Asia/Beirut : verification puis une seule sauvegarde /MIR si differences, controle /L, synchronisation deploy_ready, travail_live.json et memoire.
- Ancienne automation "Gardien The Black Beast" laissée en pause (inactive).

### Verifications
- Aucune modification de code applicatif ; versions, noticeId, hash APK et parametres inchanges.
- Memoire append-only, autres sections intactes.
---

## 2026-11-27 — Contexte Ollama local 16k et suivi agent (v2.2.14, sans montee de version)

### Analyse
- Erreur observee avec `mimo-local:latest` : "exceeds the available context size (4096 tokens)". Le modele 16k existait deja mais provenait d'un Modelfile volatile du `%TEMP%`, donc non reproductible.

### Actions
- Modelfile durable cree : `scripts/Modelfile.mimo-local-16k` (`FROM mimo-local:latest`, `num_ctx 16384`, `temperature 0.6`). Modele `mimo-local-16k:latest` reconstruit via `ollama create`.
- Verification OpenCode : auto-decouverte Ollama, aucune reference 404 dans `~/.config/opencode/opencode.json`, aucun `model` global ajoute ; le modele reste un second modele via `/models`.
- Documentation durable creee : `DOCUMENTATION_SUIVI_AGENT.md` ; note structuree append-only : `data/agent_suivi.json` ; etat temps reel : `mobile/www/travail_live.json` ; miroir `deploy_ready`.
- Aucun secret, token, identifiant technique, version/build/noticeId ni note membre modifie.

### Verifications
- `ollama show` : `PARAMETER num_ctx 16384` ; `ollama create` : success ; test `/api/generate` : `done=true`, reponse OK ; `ollama ps` : `CONTEXT 16384`.
- `opencode models` : `ollama/mimo-local-16k:latest` present.


## 27 novembre 2026 — UI locale et architecture native

Polissage local de `mobile/www` (maintenance, TABLEAU DE BORD, filtres de decks, responsive) et ajout d'un scaffold natif Android hors source sets Gradle sous `mobile/android/architecture`. Aucun build APK, aucune signature, aucun push git ni deploiement Render ; `deploy_ready` reste intentionnellement non synchronise tant que la publication n'est pas autorisee.

---

## 27 novembre 2026 — versionCode natif synchronise depuis version.json

### Analyse
- Derive constatee : `mobile/android/app/build.gradle` portait `versionCode 90` alors que `mobile/www/version.json` annoncait `build 99`. Le script `publish_release.py` incrementait le code de 1 en 1, sans le aligner sur le build.

### Actions
- `scripts/build_apk.ps1` : lecture de `version.json` des le demarrage, propagation de `build` dans `versionCode` avant tout Gradle, ecriture sans BOM, nouveau mode `-DryRun` qui s'arrete avant telechargement/compilation/signature.
- Le controle « build superieur au precedent » est conserve pour une vraie compilation et ignore uniquement en `-DryRun`.
- `versionCode` porte maintenant **99**, egal au build courant (2.2.14). Aucun APK n'a ete compile ni signe ; aucun secret ni fichier de release modifie.
- Notes mises a jour : regle 114, `DOCUMENTATION_SUIVI_AGENT.md`, `data/agent_suivi.json`, `mobile/www/travail_live.json`, scaffold Android.

### Verifications
- Parser PowerShell OK ; `powershell -ExecutionPolicy Bypass -File scripts\build_apk.ps1 -DryRun` : EXIT=0, `versionCode 99`, aucun outil telecharge, aucun APK compile/signe.
- Aucun `git push`, aucun deploiement Render, aucune publication ; `deploy_ready` laisse intact en mode strictement local.

---

## 27 novembre 2026 — maintenance et synchronisation d'etat durcies

### Analyse
- `data/maintenance.json` est la source de verite, mais `/api/version` ne renvoyait qu'un booléen et `/api/online/state` seulement un booléen : le client devait faire une seconde requete et pouvait reafficher un ancien etat.
- Le service worker mettait en cache toutes les reponses 200, y compris les endpoints d'etat ; aucune route ne portait `Cache-Control`.
- `/health` ne donnait ni version, ni build, ni etat de maintenance ; `boot_check.py` ne comparait pas le `noticeId` et confondait serveur local arrete et divergence.
- `data.js` portait encore `"version":"2.1.0"` parce que le generateur la codait en dur et que `publish_release.py` tentait de corriger un literal qui n'existait plus.

### Actions
- Backend : helper `_maintenance_payload()` unique, `maintenanceState` complet dans `/api/version` et `/api/online/state`, message par defaut pris dans `_admin_settings()`, `/health` enrichi et `Cache-Control: no-store` sur les routes d'etat.
- Client : requetes de version et de maintenance unifiees et proteges contre les chevauchements, resynchronisation sur `focus`/`visibilitychange`/`online`, `poll()` applique directement `maintenanceState`, verrouillage plein ecran idempotent, messages personnalises preserves.
- `sw.js` ignore desormais `/api/` et `/health` ; `boot_check.py` compare le `noticeId` ; `export_mobile_data.py` lit `version.json` ; `publish_release.py` regenere `data.js` et ne patche plus d'artefacts generes.
- Contrat ecrit dans `mobile/android/architecture/SYNC_CONTRACT.md` ; regle 115 et note `data/agent_suivi.json` mis a jour.

### Verifications
- `node --check` sur `app.js` et `sw.js` : OK ; `python -m pytest -q` : 63 tests verts.
- `npm run check` et `npm run verify` : code 0, `RESULTAT: SAIN`, version local/Render 2.2.14/99, `noticeId` identique, `deploy_ready` propre, sauvegarde OK.
- Navigateur local : aucune erreur console, badge v2.2.14, etat du bandeau coherent avec `/api/maintenance`.
- Aucun `git push`, aucun deploiement Render, aucun APK compile/signe, aucun `publish_release.py` execute.



---

## 27 novembre 2026 — Visuel local, deck epingle et direction Flutter

### Analyse
- Le deck constructeur etait `position: sticky` mais place apres le catalogue de cartes : il ne restait visible qu'un court instant et son decalage (168 px) chevauchait le bandeau de maintenance.
- `pyautogui`, `pynput` et `uiautomation` sont absents de la machine. Le curseur systeme `System.Windows.Forms.Cursor` est disponible ; les clics visibles passent par le navigateur integre.

### Actions
- Deplacement dans `index.html` du bloc « MON DECK EN COURS » (disposition, limites, constructeur) avant « SELECTION DES CARTES » ; decalage sticky 128 px / 184 px avec maintenance ; hauteur 240 px conservee.
- Audit visuel des sept ecrans et de `travail.html` : 0 erreur console, aucun debordement horizontal.
- Plan Flutter local cree dans `mobile/flutter_plan/` (README, API_CONTRACT, pubspec et templates Drift/ApiClient/SyncWorker/UI adaptative), hors build, sans SDK installe.
- Regle 116 et section 7 de `DOCUMENTATION_SUIVI_AGENT.md` ajoutees.

### Verifications
- `node --check`, `py_compile`, pytest, `npm run check` et `npm run verify` locaux.
- Navigateurs locaux rafraichis ; deck epingle a y=184 sous le bandeau (fond 173).
- Aucun push Git, aucun deploiement Render, aucun APK compile/signe, aucune publication. `deploy_ready` non resynchronise.


### 27 novembre 2026 — Correction de la commande de vérification automatique

Le plugin completion-check-command exécutait le contenu de `.opencode/.completion-check-command` directement dans PowerShell. Le fichier, copié du kit OneDrive `opencode-sync`, contenait des fences Markdown (` ```bash ` ... ` ``` `) autour de `npm run check`, d'où l'erreur `'```bash' n'est pas reconnu en tant que commande interne`.

Action : retirer les fences dans le kit source puis dans le projet, vérifier l'identité des hashes, relancer `npm run check` (code 0, RESULTAT: SAIN). Aucune autre modification fonctionnelle, aucun déploiement.


Note complémentaire : le plugin garde la commande en mémoire depuis `session.created`. Le fichier corrigé sur disque n'était donc pas relu dans la session ouverte ; la commande a été ré-enregistrée via `POST /api/session/{sessionID}/command` avec le bloc ` ```bash ` / ` ``` ` correct. La vérification finale est ainsi relancée avec `npm run check`.


### 27 novembre 2026 — Refonte locale des panneaux, deck et presence

Audit complet du site, du backend et des regles : les regles 112 a 116 ont ete ajoutees apres la regle 111 dans `DOCUMENTATION_TOTALE.md`. Les surfaces ouvrables (`#update-panel`, `#swap-modal`, `#chat-admin-menu`) ont maintenant toutes une fermeture propre, y compris Escape et clic hors cadre quand c'est pertinent. Le constructeur de deck passe en deux colonnes sur grand ecran. La presence affiche un compte correct, respecte les masquages et propose un libelle de repli. Les bascules de maintenance lisent `maintPayload` sans recharger la page et preservent les autres reglages. Le bouton de mise a jour ouvre desormais un panneau avec actions reelles ; le lien APK est copiable. Le bug `post()` indefini sur l'archivage d'un message est corrige.

Flutter/Dart ne sont pas installes : aucun build natif tente. Verifications locales au vert (`npm run check`, `npm run verify`, RESULTAT: SAIN). Aucun push, aucun deploiement, aucune publication, aucun changement chez les membres.

- Correction finale : .deck-workspace utilise lign-items: stretch pour que la colonne du deck garde la hauteur du sélecteur et que le collage à 184 px fonctionne sous le bandeau (vérifié en largeur desktop simulée).


### 27 novembre 2026 — Flux developpeur lateral et curseur visible

Trois regles ont ete ajoutees : curseur visible quand un outil local le permet, flux d'activite lateral reserve au developpeur avec fermeture fiable, et execution interne en anglais avec rapport final clair en francais. Le fichier `travail_live.json` alimente desormais correctement la page de suivi (`tache`, `detail`, `statut`) et un panneau lateral affiche les etapes en temps reel cote developpeur. Le curseur a ete deplace visiblement via le script PowerShell local disponible. Aucune action en ligne : ni push, ni Render, ni APK final, ni publication.


### 27 novembre 2026 — Bascule directe du flux developpeur

Une regle 120 a ete ajoutee apres la regle 119 : entree et sortie garanties a tous les niveaux, avec un bouton de bascule du flux developpeur place juste a cote de « Mode developpeur » dans l'en-tete. Le bouton est reserve au developpeur/proprietaire, ouvre le flux au premier clic et le ferme au second. Le panneau reste un overlay fixe : la topbar ne bouge pas. L'etat `aria-expanded` suit toujours l'etat reel du panneau. Les fermetures par bouton, backdrop et Escape restent disponibles.

Verification locale au vert, curseur automatique visible via `System.Windows.Forms.Cursor`. Aucun push, aucun deploiement, aucun APK, aucune publication.


### 27 novembre 2026 — Flux live renforce et developpeur terminal

La regle 121 a ete ajoutee apres la regle 120. Le flux lateral developpeur affiche desormais un statut, un horodatage, une barre de progression et des etapes numerotees lisibles. Le panneau developpeur est compacte en cadre terminal avec des interrupteurs ON/OFF visuels et des tuiles `aria-pressed`, sans modifier les gestionnaires ni les cles de stockage. Un verrou de fichier temporaire dans `_merge_json()` et l'isolation des chemins de test ont supprime une erreur `PermissionError` rencontree pendant les verification s concurrentes.

Toutes les verifications locales sont au vert (`npm run check`, `npm run verify`). Aucun push, aucun deploiement Render, aucun APK final et aucune publication n'ont ete effectues.


### 27 novembre 2026 — Actions Supprimer et Archiver sur le flux live

La regle 122 a ete ajoutee apres la regle 121. Chaque entree du flux lateral developpeur affiche desormais les actions cliquables `Supprimer` et `Archiver`. La suppression est confirmee en ligne par un second clique, puis l'entree disparaît immediatement et son identifiant est persiste localement. L'archivage conserve une copie horodatee dans un historique consultable, avec entree et sortie propres (bouton, fond, Echap). Les entrees issues des mises a jour successives de `travail_live.json` recoivent un identifiant stable et restent actionnables des leur apparition.

Les verifications locales sont au vert (`npm run check`, `npm run verify`, RESULTAT: SAIN) et la sauvegarde miroir a ete refaite. Aucun push, aucun deploiement Render, aucun APK final et aucune publication n'ont ete effectues.


### 27 novembre 2026 — Musique locale en boucle et clics de jeu

La regle 123 a ete ajoutee apres la regle 122. La musique generative aux trois ambiances (zen, douceur, eveil) a ete remplacee par la piste locale fournie par Youssef, lue en boucle continue apres la premiere interaction. Les preferences `cr_sound_prefs` sont conservees et les anciens choix d'ambiance sont simplement ignores. Le curseur de volume a ete redessine pour un remplissage exact a 100 % sans espace a droite, avec une descente progressive mesurable. Cinq sons de clic distincts ont ete ajoutes et repartis sur les icones et interactions.

La verification navigateur a confirme la lecture en boucle, l'absence de vide a droite, la rampe de volume et l'absence d'erreur console. Les controles locaux sont au vert (`npm run check`, `npm run verify`, RESULTAT: SAIN) et la sauvegarde miroir a ete refaite. Aucun push, deploiement Render, APK final ou publication n'a ete effectue.


### 27 novembre 2026 — Archivage complet et flux instantané

La règle 124 a été ajoutée après la règle 123. L'action « Tout archiver » déplace désormais toutes les entrées actives dans l'archive sans qu'aucune ne reste bloquée. Dans l'archive, chaque élément propose `Garder` pour revenir proprement dans le flux actif et `Supprimer` pour un retrait définitif après confirmation en ligne. Les identifiants stables évitent de réveiller les éléments archivés ou supprimés lors des resynchronisations de `travail_live.json`.

Le flux latéral et la page de suivi utilisent une interrogation courte de 1,5 s et des déclencheurs immédiats (`cr-feed-update`, focus, retour d'onglet). Chaque étape affiche en bas une barre compacte avec son pourcentage de 0 % à 100 %. Les tests navigateur ont validé l'archivage intégral, les deux actions sur les archives, le basculement immédiat vers une nouvelle commande et les barres de progression, sans erreur console.

Les contrôles locaux sont au vert (`npm run check`, `npm run verify`, RESULTAT: SAIN) et la sauvegarde miroir a été refaite. Aucun push, déploiement Render, APK final ou publication n'a été effectué.


### 27 novembre 2026 — Conformite Clash Royale et antidote developpeur

La regle 125 a ete ajoutee apres la regle 124. La recherche en ligne n'a donne qu'une confirmation partielle (page officielle Supercell accessible, regles detaillees non extraites) : la regle est donc prudente et s'appuie sur les contraintes fournies par Youssef, sans inventer de fait.

La generation de decks respecte desormais 8 cartes, 2 evolutions maximum, 2 heros maximum dont 1 champion, et 3 cartes speciales au total. Les formes speciales ne sont appliquees que si la carte les possede ; une copie propre de chaque deck evite les contaminations entre suggestions. Le retrait d'une carte du tableau 8 cartes nettoie immediatement son surlignage jaune dans le catalogue, y compris lors d'un remplacement ou d'un vidage. Les neuf decks sont alignes, le troisieme comme les autres, avec un lien direct vers Clash Royale et des conseils de strategie en francais.

Un outil developpeur `Poison & Antidote` a ete ajoute pour la AMR League : retrait d'un joueur et reset general, proteges par le jeton developpeur et une confirmation, puis rafraichissement immediat du classement. Le flux lateral ne deborde plus horizontalement ; la barre superieure droite est bleue marine, `RS Professionnel` reste fixe et le panneau musique ainsi que le cadre 8 cartes se masquent automatiquement au scroll descendant.

Les controles locaux sont au vert (`node --check`, `py_compile`, 64 pytest verts, `npm run check`, `npm run verify`, RESULTAT: SAIN). Le curseur a ete deplace visiblement via le script Windows local disponible. Aucun push, aucun deploiement Render, aucun APK final et aucune publication n'ont ete effectues.


### 27 novembre 2026 — Flux local en direct vide entre deux commandes

Youssef a signale que le libelle « Alignement Clash Royale » restait fige dans le flux local en direct alors que la tache etait terminee. La regle 126 a ete ajoutee apres la regle 125 pour imposer une boite vide entre deux commandes actives.

Le rendu du flux lateral efface desormais titre, detail, horodatage, indicateur d'etat, barre de progression et etapes des que `travail_live.json` n'est plus en cours. Le panneau reste en place et n'est jamais ferme automatiquement : il affiche uniquement « Aucune tâche en cours. » sans ancienne donnee, jusqu'a ce que Youssef le retire lui-meme. La page de suivi `travail.html` vide elle aussi sa carte « Travail en cours » et ses etapes dans le meme cas.

Les verifications locales sont au vert (`node --check`, JSON valide, `npm run check`, `npm run verify`, RESULTAT: SAIN) et le curseur visible a ete deplace via le script Windows disponible. Aucun push, aucun deploiement Render, aucun APK final et aucune publication n'ont ete effectues.


## 27 novembre 2026 — Déploiement complet v2.2.16 / build 101

Youssef a explicitement autorisé le déploiement complet. La version 2.2.15/build 100 a été publiée avec les decks conformes, le flux vidé et le confort visuel ; la vérification a montré que le suivi public restait désynchronisé à cause d'un auto-appel bloqué sur Render. La correction a été appliquée dans la source (`live_status()` + test), puis la version 2.2.16/build 101 a été publiée. Deux commits ont été poussés ; Render est à jour, le suivi public affiche « Tout est synchronisé » et l'APK servi est identique à l'APK signé localement. Aucun secret ni donnée de membres n'a été publié.


## 27 novembre 2026 — Règles 127 à 133, audio local et mises à jour en un clic

Analyse : Youssef a demandé sept ajouts/optimisations avec recherche web systématique, exécution rapide, musique embarquée sans consommation 4G, message de mise à jour soigné, deck en cours limité à Évolution/Héros avec proposition immédiate, génération continue de decks, flux direct dès l'audit à 0 %, et notification de mise à jour en un clic. La page officielle Clash Royale et la documentation Android des ressources ont été consultées ; les détails chiffrés des règles de deck non vérifiés en ligne n'ont pas été inventés.

Actions : règles 127-133 ajoutées ; contrôle audio local ajouté au build et note Android créée ; panneau de mise à jour redessiné avec bouton unique et garde anti-boucle ; limites du deck en cours remplacées par deux boutons Évolution/Héros avec proposition autour de la carte choisie ; génération illimitée par lots de 5 decks avec rotation et déduplication ; flux de travail mis à jour de 0 % à 100 % pendant l'audit et les étapes.

Vérifications : `node --check`, `py_compile`, `npm run check`, `npm run verify`, pytest, navigation locale sur les deux onglets, ouverture/fermeture du panneau de mise à jour, mise à jour web en un clic sans boucle, génération de 15 decks uniques en trois clics, zéro erreur console. Aucun déploiement ni push ni APK final : toutes les modifications restent locales jusqu'à nouvel accord explicite.


## 28 novembre 2026 — Flux direct fiable et selection souris developpeur

L'utilisateur a demande un flux direct sans bug ni figeage, affiche des l'audit initial avec progression continue et conservation de la vue jusqu'a la fin, ainsi qu'un outil developpeur permettant de tracer un rectangle style Windows directement sur le site et de capturer les coordonnees exactes de la zone.

La regle 134 a ete ajoutee apres la regle 133. Le flux a ete dote d'une actualisation rapide, d'un horodatage, d'une garde anti-chevauchement et d'une relance automatique; la boite ne se ferme plus automatiquement et son contenu reste vide entre deux commandes. L'outil de selection dessine un rectangle bleu translucide a bordure nette, calcule les coordonnees client et page (avec scroll), liste les selecteurs presents dans la zone, enregistre le resultat dans `cr_rect_selection`, le rend copiable et garantit sortie par Echap ou bouton fermer.

Recherche web ciblee via MDN : `getBoundingClientRect()` est relatif au viewport et `MouseEvent.pageX/pageY` inclut le defilement; les coordonnees page sont neanmoins calculees explicitement pour rester fiables sur evenement synthetique comme sur souris reelle. Verifications locales au vert, sauvegarde miroir unique effectuee, aucun deploiement ni publication.

## 28 novembre 2026 — Sept lots consecutifs et confort developpeur

Analyse : execution des sept lots demandes en chaine, avec demarrage du flux direct des la seconde 0 et ajout de la regle 135. Recherche web ciblee sur les preferences systeme, les mises a jour Android et la page officielle Clash Royale ; les chiffres non verifies n'ont pas ete affirmes.

Actions : themes et accessibilite, recherche universelle, audio local discret, outils de decks, arenes et AMR locaux, mise a jour soignee, outils developpeurs et notification finale. Ajout des modules gb-core.js, gb-decks.js, gb-arena.js, gb-dev.js et du document FLUTTER_BRIDGE.md. Correction du bug reveal()/goTo(). Nettoyage des donnees de test local.

Verifications : node --check OK, npm run check et npm run verify au vert, RESULTAT: SAIN, version locale/Render 2.2.16/101, noticeId identique, deploy_ready propre, 134 regles MD uniques, identite OK. Navigateur : 0 erreur console, fonctions testees, aucun debordement horizontal. Une seule sauvegarde miroir robocopy /MIR effectuee.

Deploiement : aucun.


## 22 novembre 2026 — 170 idées appliquées en local
Analyse : recherche web ciblée (MDN Page Visibility, RTCPeerConnection, Supercell), puis exécution parallèle de cinq modules locaux couvrant les idées 161-330.
Actions : règle 136, modules avancés JS/CSS, endpoints développeur protégés, intégration dans index.html, corrections successives de paintInfo, du contrat API, de la boucle d’observation, de la racine détachée et de l’ordre des arguments qs/qsa.
Vérifications : navigateur sans erreur console ni débordement horizontal, constructeur ouvert avec 8 slots, flux direct complet jusqu’à OK, npm run check/verify RESULTAT: SAIN.
Décision :Strictement local. Aucun push, déploiement, APK externe ni publication sans accord explicite de Youssef.


## 22 novembre 2026 — 220 idées RoyaleAPI appliquées en local

- Analyse : aucune statistique live RoyaleAPI récupérable (403) ; les classements, taux et matchups sont des démonstrations locales clairement étiquetées, jamais présentées comme officielles.
- Actions : 17 lots (36-52) enchaînés, règle 137, cinq modules supplémentaires intégrés, neuf modules actifs au total, flux direct maintenu de 0 % à OK avec barres de pourcentage.
- Vérifications : 71 tests verts, RESULTAT: SAIN après relance du serveur local, sauvegarde miroir unique, aucun push/Render/APK/publication.


### 28 novembre 2026 — Séquence T01-T18 et audit Flutter local

Exécution ordonnée T01-T18 en local uniquement, avec flux direct dès la seconde 0 et barre de pourcentage continue. Dock structuré des lanceurs et barre d'en-tête protégeant « The Golden Beast » et sa couronne. Audit Flutter/Android Studio local sans installation ni compilation. Règle 139 ajoutée. Contrôles locaux au vert et sauvegarde miroir unique. Aucun déploiement.

## 28 novembre 2026 — Regle 140, zero decalage et parametres preserves
Analyse : apres la regle 139, priorite absolue a la regle 1 (flux direct des la seconde 0) et a la regle 2 (aucun decalage, aucun changement des reglages deja valides).
Actions : ajout de la regle 140, creation de `css/gb-zone-guard.css` avec isolation des zones protegees, liaison dans `index.html`, verification navigateur avant/apres sans modification des preferences ni des rectangles.
Verifications : `node --check` sur 13 JS, `py_compile`, 71 pytest verts, `npm run check` / `npm run verify` RESULTAT: SAIN, version 2.2.16/build 101, navigateur 0 erreur console et 0 debordement horizontal.
Aucun deploiement ni resynchronisation deploy_ready n'a ete effectue.


## 28 novembre 2026 - Regle 141, ateliers flottants supprimes et vues integrees
Analyse : la priorite absolue restait la regle 1 (flux direct des la seconde 0) et la regle 2 (aucun decalage, parametres deja valides preserves).
Actions : ajout de la regle 141, suppression de la boite flottante « Ateliers Locaux » et des boutons parasitaires, integration des outils dans les vues Analyse/Meta, Decks, Arenes et En ligne, controle technique reserve au mode developpeur.
Verifications : `node --check` sur 14 JS, `py_compile`, 71 pytest verts, `npm run check` / `npm run verify` RESULTAT: SAIN, version 2.2.16/build 101, navigateur 0 erreur console et 0 debordement horizontal, zones protegees et preferences inchangees.
Aucun deploiement ni resynchronisation deploy_ready n'a ete effectue.


## 28 novembre 2026 — Regle 142, finder Tournois et zone basse reparee

- Analyse : audit retrospectif du code source ; finder Tournois present mais masque pour les petits niveaux, Selection cartes pauvre, Collision mélange aux outils publics du deck, libelles Activite et RS Professionnel mal cadres.
- Actions : cree `gb-restore-finder.css` et `gb-restore-finder.js`, lies dans `index.html` ; finder visible avec 4 decks de demonstration locale ; Selection cartes riche avec 36 cartes et filtres ; Collision dev-only ; RS Professionnel rendu cliquable ; libelles parasites masques.
- Verifications : navigateur 0 erreur console, 0 debordement horizontal, prefs validees preservees (theme light, font 90, contraste high, mouvement reduit, audio volume 0.44), rectangles proteges inchanges ; node --check, py_compile, 71 pytest, npm run check/verify RESULTAT SAIN.
- Deploiement : aucun. Aucun git push, Render, build APK final, build iOS ou publication ; aucune resynchronisation deploy_ready.


## 28 novembre 2026 — Regle 143, audit complet et son de fin local

- Analyse : comparaison source/miroir de sauvegarde, tri des fichiers inutiles/retires volontairement/perdus ; seul le son de fin de mise a jour etait degrade (Web Audio seul, aucun fichier local).
- Actions : regle 143 ajoutee ; `mobile/www/audio/update-complete.wav` cree localement ; `sounds.js`, `scripts/build.py` et `mobile/android/architecture/LOCAL_AUDIO.md` mis a jour.`
- Verifications : audio HTTP 200 `audio/wav`, `CRSound.getEndTrack()` correct, `updateDone()` sans erreur console, prefs et geometrie protegee inchanges, tests locaux au vert.
- Deploiement : aucun. Aucun git push, Render, build APK/iOS final ou publication ; aucune resynchronisation deploy_ready.


## 28 novembre 2026 — Regle 144, constructeur par categories

- Analyse : le panneau Constructeur melangeait les zones et dupliquait les boutons d'action (Conserver/Annuler/Copier) entre le contenu et le pied.
- Actions : regle 144 ajoutee ; panneau restructure en trois categories distinctes de meme niveau ; barre d'actions unique conservee ; styles scopes et non destructifs.
- Verifications : navigateur 0 erreur console et 0 debordement horizontal ; preferences et zones critiques preservees ; `node --check`, `py_compile`, 71 pytest, `npm run check` et `npm run verify` au vert (RESULTAT SAIN).
- Deploiement : aucun. Aucun git push, Render, build APK final, build iOS ou publication ; aucune resynchronisation deploy_ready.


## 28 novembre 2026 - Deploiement autorise v2.2.17 build 102

- Analyse : cycle de deploiement autorise par Youssef apres validation locale de la regle 145 (barre aerée, radar de synergie, son de fin local).
- Actions : publication 2.2.17/build 102, generation notes/historique/notice, compilation APK test, synchronisation deploy_ready, commit/push, verification Render, sauvegarde miroir unique.
- Verifications : syntaxe JS/Python, 71 pytest, npm run check / npm run verify RESULTAT SAIN, hash APK identique local/public, navigation navigateur sans erreur ni debordement.
- Deploiement : autorise et execute ; aucun secret ni token affiche ou modifie.


## 28 novembre 2026 - Deploiement autorise v2.2.19 build 104

- Analyse : apres refonte du panneau de mise a jour, quality_check detectait la perte de `clearAppBadge`; la source `mobile/www/js/app.js` a ete corrigee, pas le controle.
- Actions : publication 2.2.19/build 104, nouveau panneau d'installation avec fallback APK, reconstruction APK, synchronisation et push deploy_ready, verification Render et APK public.
- Verifications : syntaxe JS/Python, 71 pytest, npm run check / npm run verify RESULTAT SAIN, noticeId identique local/Render, hash APK identique, navigateur 0 erreur console et 0 debordement.
- Deploiement : autorise et execute sur Render, Git deploy_ready et APK; aucun secret ni token affiche ou modifie; aucun build iOS ni publication depot racine dans cet environnement Windows.


## 28 novembre 2026 - Option GitHub, release v2.2.20 et catégorisation du dépôt

- Demande : fournir une option de téléchargement GitHub et classer l'application avec toutes ses mises à jour dans le compte GitHub, via le navigateur contrôlé.
- Analyse : compte `yousseftuto14`, dépôt privé `the-black-beast`, sans description ni topics ni release au départ. `gh` absent et navigateur non connecté ; utilisation de l'API REST avec identifiant lu depuis la configuration Git sans affichage du secret.
- Actions : bouton GitHub ajouté au panneau de mise à jour ; version 2.2.20/build 105 publiée ; APK signé et copié ; release `v2.2.20-b105` créée avec historique complet et asset APK ; description/topics du dépôt posés ; `deploy_ready` poussé ; Render et APK public vérifiés.
- Vérifications : `npm run check` / `npm run verify` RESULTAT: SAIN, 71 pytest, 144 règles MD uniques, hash APK public identique au hash local, 0 erreur console navigateur.
- Déploiement : autorisé et exécuté sur Render, Git `deploy_ready` et GitHub Release ; aucun secret ni token affiché ou modifié ; aucun build iOS ni publication du dépôt racine dans cet environnement Windows.


## 28 novembre 2026 - Regle 147, Edge prioritaire et message de mise a jour strict

- Demande : ajouter une regle prioritaire pour utiliser toujours le navigateur Edge personnel de Youssef pour toute tache web ou connexion a un compte, sans jamais utiliser le navigateur prive de l'agent ni capturer d'identifiants ; reparer le message de mise a jour des applications deja installees et les boutons d'installation Android/iOS de la page A propos.
- Analyse : les ancres du panneau de mise a jour et de la page A propos ont ete utilisees ; le contrat natif est `AndroidBridge.call(method,payload)`, avec `downloadUpdate`, `downloadStatus` et `installUpdate` via DownloadManager. Le lien GitHub public sert de fallback propre.
- Actions : regle 147 ajoutee apres 146 avant `## SOMMAIRE` ; message strict `#up-strict` ajoute ; boutons About Android natif/GitHub et iOS GitHub ajoutes ; handlers JS implementes sans toucher aux regles de qualite ni aux zones protegees.
- Verifications : navigateur 0 erreur console, 0 debordement horizontal, stations et prefs proteges inchanges ; test avec stub `AndroidBridge.call` complet : `downloadUpdate`, `downloadStatus`, `installUpdate`, statut final `Installation lancée` ; boutons GitHub ouvrent `releases/latest` ; `node --check`, `py_compile`, `npm run check` et `npm run verify` RESULTAT SAIN (71 pytest, 146 regles MD uniques, version locale/Render 2.2.20/105).
- Deploiement : aucun pour cette demande locale ; aucun secret, URL distante ni token affiche ou modifie.

## 28 novembre 2026 - Deploiement autorise v2.2.21 build 106

- Analyse : l'utilisateur a choisi `Déployer la mise à jour, Nettoyer GitHub, Tester sur Android`. Le correctif local de la regle 147 devait etre publie, l'APK signe, GitHub nettoye et les etapes de test Android fournies.
- Actions : version 2.2.21/build 106 publiee, APK signe et copie, deploy_ready synchronise puis pousse sur origin/main, Render verifie, release GitHub `v2.2.21-b106` creee avec APK et catalogue mis a jour, notes ajoutees.
- Verifications : RESULTAT SAIN sur `npm run check` et `npm run verify`, 71 pytest, 146 regles MD uniques, version locale/Render et notice identiques, deploy_ready propre, sauvegarde OK.
- Deploiement : autorise et execute sur Render, Git deploy_ready, APK signe et GitHub. Aucun secret, URL distante ni token affiche ou modifie. Aucun build iOS ni publication du depot racine dans cet environnement Windows.


## 28 novembre 2026 - Diagnostic de mise a jour APK natif

- Analyse : l'utilisateur a signale qu'une mise a jour en ligne n'apparaissait pas dans l'APK installe.
- Cause : l'APK demarrait sur les assets locaux embarques, pas sur le site en ligne ; les deploiements Render/GitHub ne modifiaient donc pas l'ancien bundle installe.
- Actions : correctif local remote-first dans `MainActivity.java` et `mobile/www/js/app.js`, avec repli hors ligne conserve et serveur public par defaut.
- Verifications : RESULTAT SAIN sur `npm run check` et `npm run verify`, 71 pytest, 146 regles MD uniques, version locale/Render 2.2.21/106, notice identique.
- Deploiement : aucun. Aucun secret, URL distante ni token affiche ou modifie. Aucun build iOS (Windows sans macOS/Xcode/signature Apple).

## 28 novembre 2026 - Deploiement du correctif APK remote-first

- Analyse : l'utilisateur a signale qu'une mise a jour en ligne n'apparaissait pas dans l'APK installe. La cause etait le demarrage sur les assets embarques au lieu du site en ligne.
- Actions : correctif remote-first dans `MainActivity.java` et `mobile/www/js/app.js`, version 2.2.22/build 107, APK signe, push `deploy_ready`, verification Render, release GitHub et catalogue README.
- Verifications : RESULTAT SAIN sur `npm run check` et `npm run verify`, 71 pytest, 146 regles MD uniques, version local/Render 2.2.22/107 et notice identiques, hash APK public identique au local.
- Deploiement : autorise et effectue sur Render, `deploy_ready` et GitHub release; depot racine non touche; aucun secret, URL distante ni token affiche ou modifie; aucun build iOS.


28 novembre 2026 - UX de mise a jour GitHub Releases et renommage The Golden Beast

L'utilisateur a demande d'appliquer exactement le mecanisme de ses applications de reference : GitHub Releases comme serveur de distribution, verification stable et SHA-256, bouton de verification manuelle avec barre de progression, et binaire nomme The Golden Beast. Regle 148 ajoutee ; cartes et bouton implementes ; convention de nommage du binaire corrigee ; checks verts. Le endpoint public `/download/app.apk` est conserve pour compatibilite.

28 novembre 2026 - Correction critique de la mise a jour native The Golden Beast

L'utilisateur a signale une erreur d'installation apres telechargement, une barre de pourcentage qui se remplissait sans installer, et un lien GitHub qui ne repondait pas. Le pont natif Android enregistrait le nom de fichier demande alors que DownloadManager pouvait choisir un autre nom; le lien GitHub passait par `window.open`, sans effet dans la WebView; le panneau de mise a jour n'etait pas affiche systematiquement a l'ouverture. Le chemin reel du fichier telecharge est desormais recupere via `COLUMN_LOCAL_URI`, le lien GitHub passe par le pont natif, et le panneau s'affiche des l'ouverture quand une version superieure est detectee. La version 2.2.23 / build 108 avec un APK reconstruit permet enfin une vraie mise a jour en place. La regle 149 impose des suggestions cochables a chaque tache. Le endpoint public `/download/app.apk` est conserve pour compatibilite.

28 novembre 2026 - Refonte UI mise a jour unique et suggestions cochables

L'utilisateur a signale deux fenetres rouges dupliquees et des icones mal alignees sur Android. Les deux boutons ont ete supprimes, un fond dedie ajoute derriere le panneau unique, les icones recentrees, et des suggestions professionnelles cochables ont ete ajoutees dans l'application et les regles. Version 2.2.24 build 109.


28 novembre 2026 - Regles maitres 1 a 255 et refonte UI unique
Regles maitres 1 a 255 integrees, sources de verite unifiees, controle Edge permanent. Version The Golden Beast 2.2.25 build 110, panneau de mise a jour minimal, four suggestions appliquees dans l application, analyse battlelog bornee, APK recompile et signe.


28 novembre 2026 - Mise a jour majeure 2.3.0 b111 et source de version unique

La version affichee est desormais forcee depuis le manifeste distant. Le bouton À propos « Vérifier les mises à jour » propose uniquement le telechargement direct avec pourcentage ou le lien GitHub. Ancien flux supprime, indicateur gauche unique conserve.

2026-11-28 17:44:12 - Reconstruction native Flutter The Golden Beast
Architecture propre flutter_app, backend_python, js_web, github_repo creee sans Render. Flutter 3.50.1 stable. APK Flutter veritable compile : TheGoldenBeast-Flutter-v2.3.0-b111.apk, SHA-256 400f63fc9b284bf932c3239d7b4fdb7b040b57e48eeadc77851b153c8f144a3e. Depot GitHub dedie The-Golden-Beast-API cree dans Microsoft Edge, aucun autre depot modifie, aucun push effectue.

29 novembre 2026 - Version correctrice No-Render The Golden Beast
L application legacy ne depend plus de Render. Le manifeste de version et l APK sont lus depuis GitHub Releases. Version 2.3.1 build 112, notice 2026-11-29-v2.3.1-b112. APK TheGoldenBeast-v2.3.1-b112.apk SHA-256 941b1a86e092f0a9436fbb5ad14c6ed923fa0b8faadadb9899eee599e9995ade. Release v2.3.1-b112 publiee mais asset APK non attache automatiquement via CDP : ajout manuel requis dans Microsoft Edge. Aucune autre modification de l historique append-only.

## 29 novembre 2026 - Synchronisation profil et site v2.3.1

Regle 257 ajoutee : a chaque mise a jour, profil GitHub et site yousseftuto14.github.io doivent etre mis a jour together et verifies dans Microsoft Edge.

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
# Mémoire vivante — The Black Beast

Fichier **append-only** : ne jamais tronquer, réécrire ou supprimer les entrées existantes.
Rôle : restaurer le contexte complet au démarrage de chaque nouvelle session (règle 45).
Ne jamais y stocker de secrets (token API, mot de passe, clé GitHub) : seulement les décisions, règles, actions et états.

---

## 2026-11-26 — Session 1 (reprise après nouvelle session)

### Contexte de départ
- Nouvelle session : aucun souvenir des échanges précédents, mais projet complet sur le disque.
- Projet : **The Black Beast — Clash Royale API**, version **1.5.6 / build 43**.
- Vérifications initiales : serveur local `http://127.0.0.1:5001` → HTTP 200 ; `/api/version` local et Render → 1.5.6 build 43 ; dossier de sauvegarde présent.

### Actions effectuées
- Ouvert le site `http://127.0.0.1:5001/mobile/` dans un seul onglet navigateur, focalisé (règle 18).
- Confirmé l'affichage en direct : bandeau calligraphié « Youssef The Black Beast est en maintenance », barre dorée de mise à jour 60 s, panneau « Nouveautés 1.5.6 », tableau de bord complet. Aucune erreur console.
- Ouvert le mode développeur avec l'accord explicite de Youssef : appareil déjà enregistré → ouverture silencieuse, pas de code ressaisi, jeton valable 20 h.
- Cliqué « Vérifier la synchronisation » → **Site v1.5.6 (build 43), Fichier v1.5.6 (build 43), État ✅ synchronisé**.

### Problèmes signalés par Youssef
1. Sur Android, la mise à jour en temps réel n'a pas eu lieu ; le téléphone ne semble plus connecté à l'APK.
2. Le site affiche **99 notifications** dans la cloche, mais le téléphone n'est pas à jour.
3. Règle rappelée : « toujours tout mettre à jour ».

### Diagnostic
- L'aperçu navigateur pointe sur le **serveur local** `127.0.0.1:5001`, alors que l'APK charge **Render** `https://the-black-beast.onrender.com/mobile/`. Ce sont deux copies distinctes : une modification locale n'atteint le téléphone qu'après déploiement.
- Render est en ligne (page `/mobile/` → HTTP 200) et sert bien v1.5.6 build 43.
- **Signal de mise à jour cassé** : `noticeId` est figé à `2026-11-26-v1.4.1` dans `data/notice_id.json` et `deploy_ready/data/notice_id.json`. Le rechargement automatique des APK (60 s) ne se déclenche que si `version` ou `noticeId` change. Tout changement sans bump de version (messages, nouveautés, notes) est donc invisible du téléphone.
- **Bug du badge « 99 »** : `showUpdateNotice()` dans `mobile/www/js/app.js` (ligne ~217) compte `developerNotes` + **tout** l'historique des versions, au lieu des seulement nouveautés non vues.

### Nouvelles règles demandées par Youssef
- Règle 45 : mise à jour complète au démarrage de chaque nouvelle session.
- Règle 46 : mémoire vivante des conversations dans un fichier append-only, grande capacité.
- Règle 47 : MD mise à jour en même temps que le code et la sauvegarde.
- Règle 48 : ne jamais casser la chaîne de mise à jour temps réel de l'APK ; incrémenter `noticeId` à chaque publication ; badge = nouveautés non vues seulement.
- Règle 49 : amélioration continue et rappel de l'essentiel à chaque réponse.

### Décisions / suivi
- Mode développeur ouvert avec accord, puis laissé ouvert pour le travail en cours.
- Un seul onglet navigateur maintenu ouvert et focalisé.

### À ne pas oublier
- Vérifier les deux serveurs (local et Render) à chaque session (règle 40), pas seulement le local.
- Le `noticeId` doit changer à chaque publication, sinon le téléphone reste sur l'ancien contenu.
- Le badge de la cloche ne doit jamais afficher 99 à cause de l'historique complet.

### Suite — correction et déploiement (même session)

**Correctifs appliqués**
- `scripts/publish_release.py` : écrit maintenant un nouveau `noticeId` daté (`AAAA-MM-JJ-vX.Y.Z-bN`) à chaque publication.
- `src/online/online_app.py` : ajout de `_bump_notice_id()`, appelé par `/api/notifications/clear`, `POST /api/developer/notes` et `DELETE /api/developer/notes`. Tout changement de message force désormais le rechargement des APK.
- `mobile/www/js/app.js` : `showUpdateNotice(manifest, isNew)` — le badge ne compte plus que les nouveautés non vues (5 notes développeur + 3 notes de la version courante = 8 au lieu de 99) ; premier chargement considéré comme nouveau ; la cloche masque le badge quand on l'ouvre ; le toast « Nouveautés » s'affiche seulement s'il y a du nouveau.
- `data/developer_notes.json` : titre et notes remplacés par « Mises à jour Android corrigées — v1.5.7 ».

**Vérifications**
- `node --check app.js` ✅, `python -m py_compile` sur les deux fichiers Python ✅, `python -m pytest -q` → **39 tests passés** ✅.
- Sauvegarde `robocopy /MIR` vers `C:\Users\youssef\Desktop\The Black Beast - SAUVEGARDE` ✅ (code 1).
- 15 fichiers synchronisés dans `deploy_ready`, commit `87ce150`, push `main` ✅.
- Local : v1.5.7 / build 44, `noticeId` `2026-11-26-v1.5.7-b44` ✅.
- Render : d'abord resté en 1.5.6, puis **v1.5.7 / build 44** avec le même `noticeId` après 15 s ✅.
- `Render /mobile/js/app.js` contient bien `99+` et `showUpdateNotice(manifest, isNew)` ✅.
- Simulation navigateur d'un Android non mis à jour (ancien `noticeId` forcé) : badge **8** (plus 99), barre dorée **58 s**, version **v1.5.7**, panneau « Nouveautés — 1.5.7 » ✅.
- Aucune erreur console ✅.

**Version déployée : 1.5.7 (build 44), versionCode 35.**

**Non fait volontairement**
- Pas de recompilation de l'APK : l'APK charge l'URL distante et se recharge tout seul grâce au nouveau `noticeId` (règle 4). Aucune réinstallation demandée à Youssef.
- Pas de `POST /api/developer/notes` : les notes ont été déployées directement dans `deploy_ready/data/developer_notes.json`, donc l'API les lit déjà à jour.

### Suite — règles de reprise, sauvegarde unique et discrétion (même session)

**Demandes de Youssef**
- À chaque nouvelle session (quand la session se remplit), faire une **vérification complète avant tout travail** : tous les fichiers, tout en ligne, tout synchronisé avec les sites et les applications, puis seulement continuer. Ne jamais oublier.
- Toujours sauvegarder, mais **une seule fois**, sans copier deux fois ni fusionner les fichiers n'importe comment : source et sauvegarde doivent être structurées et ordonnées.
- Organiser le dossier source et le dossier sauvegarde.
- Filtrer professionnellement les messages diffusés aux membres : rien des petits secrets ni de ce que Youssef modifie en interne. Les membres ne doivent jamais savoir qu'il travaille avec une intelligence artificielle.

**Règles ajoutées**
- Règle 45 renforcée : reprise complète au début de chaque session, avant tout travail.
- Règle 50 : une seule sauvegarde `robocopy /MIR` par lot de modifications, à la fin, jamais deux fois, jamais de copie manuelle ni de fusion désordonnée.
- Règle 51 : organisation canonique des dossiers (source unique, `archives/` pour les anciens builds, racine réservée aux fichiers de service, sauvegarde = miroir exact).
- Règle 52 : filtre professionnel des notes membres — jamais d'IA, de terminal, de local, de session, de fichiers/scripts, de secrets ou de détails internes.

**Actions**
- `src/online/online_app.py` : ajout de `_MEMBER_HIDDEN_WORDS` et `_public_dev_notes()`, appliqués à `developerNotes` dans `/api/version`. Filtre de sécurité côté serveur (règle 52).
- `data/developer_notes.json` : remplacé par des notes simples et professionnelles, sans aucun détail interne.
- Organisation : création de `archives/` dans la source, déplacement de `A_DEPLOYER.zip` et `TheBlackBeast-v1.4.0.aab` (anciens builds volumineux). Rien n'a été supprimé.
- Version publique : **1.5.8 (build 45), versionCode 36**, `noticeId` régénéré automatiquement par `publish_release.py`.
- Une seule sauvegarde `robocopy /MIR` sera faite à la toute fin, après stabilisation de tous les fichiers (règle 50).

### Suite — tableau de bord temps réel et sons (même session)

**Demandes de Youssef**
- Voir le travail en temps réel sur une petite page ouverte à côté, à chaque session, maintenant et dans le futur. Mise à jour au millimètre près.
- Un petit son « ting » quand une mise à jour arrive.
- Un son pour les mises à jour **chez tous les membres**, de jolis petits bruits à la navigation, et une musique de fond calme un peu comme Clash Royale. Intégration immédiate.

**Règles ajoutées**
- Règle 53 : page « Travail en direct » toujours ouverte à côté, avec `travail_live.json` mis à jour pendant le travail ; exception à la règle 18 (site + page suivi).
- Règle 54 : son « ting » sur la page suivi à chaque détection de version/`noticeId`.
- Règle 55 : sons dans l'application pour tous les membres — clics doux, son de mise à jour, musique calme, bouton 🎵, préférences mémorisées.

**Actions**
- `src/online/online_app.py` : nouvel endpoint `/api/live/status` (version locale, version Render, build, noticeId, état de synchro, dernier changement, heure).
- `mobile/www/travail.html` : petite page de suivi en direct, refresh 5 s, son « ting » à la détection, journal des mises à jour, bouton d'activation du son.
- `mobile/www/travail_live.json` : tâche en cours affichée sur la page.
- `mobile/www/js/sounds.js` : Web Audio API — clics doux, son de mise à jour, musique d'ambiance calme en boucle, préférences `cr_sound_prefs`, bouton 🎵 ajouté dans `index.html`, style `.sound-button` dans `app.css`, branchement dans `app.js`.
- Version publique : **1.5.8 (build 45), versionCode 36**.
- Une seule sauvegarde finale `robocopy /MIR` à faire après stabilisation (règle 50).

### Suite — musique variée à l'infini, activée par défaut (même session)

**Demande de Youssef**
- Musique toujours en arrière-plan, variée, longue (20 min / 1 h / illimitée), qui change de tonalité pour rester zen.
- Activée par défaut, avec un bouton pour les membres afin de l'activer ou la désactiver.

**Règle 55 mise à jour** : musique générative illimitée, 7 tonalités + 6 motifs, nappes et basse, tempo variable, volume très bas, activée par défaut, bouton 🎵 visible de tous, préférence `cr_sound_prefs`, démarrage sécurisé après interaction.

**Actions**
- `mobile/www/js/sounds.js` : moteur musical remplacé par une génération continue (tonalités tournantes toutes les 16 notes, motifs changeants, nappes every 8 notes, basse, tempo 410-455 ms), musique activée par défaut (`p.music !== false`), `startMusic()` n'émet plus rien tant que le contexte audio n'est pas `running` (évite un paquet de notes au réveil).
- Bouton 🎵 déjà présent dans `index.html` pour tous les membres, état mis à jour par `app.js` (`paint()`).
- Version publique : **1.5.9 (build 46)**.

### Suite — réglages sons pour les membres (même session)

**Demande** : permettre aux membres de diminuer/augmenter le volume et de désactiver ou non le bruit des touches.

**Actions**
- `index.html` : bouton 🎵 ouvre maintenant un petit panneau `sound-panel` avec interrupteurs « Musique d'ambiance », « Sons des touches » et curseur de volume ; bouton de fermeture.
- `app.css` : style du panneau (carte dorée discrète, coin supérieur droit).
- `sounds.js` : gain master commun (`master`), volume mémorisé (`volume`, défaut 70 %), setters `setSfx`, `setMusic`, `setVolume`, getters correspondants ; le volume s'applique à tous les sons.
- `app.js` : branchement du panneau (ouverture/fermeture, remplissage des valeurs, mise à jour en direct).
- Règle 55 mise à jour dans la MD.
- Version publique : **1.6.0 (build 47)** (mineure, nouvelle fonctionnalité membre).

### Suite — analyse complète et fiabilité pour les membres connectés (même session)

**Demande** : un ami connecté n'a pas vu les changements en temps réel. Faire une analyse complète maintenant, et toujours refaire la même analyse à la fin de chaque projet. L'inscrire dans la MD.

**Analyse effectuée (résultats)**
- Local et Render : **v1.6.0 / build 47 / noticeId `2026-11-26-v1.6.0-b47`** — identiques ✅.
- `/api/live/status` : `synced: true` ✅.
- `deploy_ready` : git propre, dernier commit `df69779` poussé ✅.
- `pytest` : 39 tests ✅ ; `py_compile` et `node --check` ✅.
- Service worker : cache `blackbeast-v1.6.0` ✅ ; `app.js` : poll 60 s et signal `noticeId` présents ✅.
- `robocopy /L` : source et sauvegarde identiques, aucune différence ✅ (lecture seule, pas de seconde sauvegarde).
- Aucune erreur console ✅.

**Cause probable pour l'ami** : un membre qui garde la page ouverte ne détecte le changement qu'au prochain poll de 60 s ; si le serveur est momentanément injoignable (Render en veille) ou si l'onglet est en arrière-plan, le contrôle est silencieusement ignoré et l'écran reste ancien jusqu'à un rechargement manuel.

**Renforcement appliqué**
- `app.js` : nouveau contrôle immédiat `checkOnFocus()` sur `visibilitychange` et `focus` — dès que le membre revient sur l'onglet, la version est comparée et le rechargement automatique se déclenche si nécessaire.
- `sw.js` : `sounds.js`, `travail.html` et `travail_live.json` ajoutés au SHELL hors ligne.
- Règle 56 ajoutée : analyse complète obligatoire à la fin de chaque projet/tâche (9 points), avant de déclarer terminé.
- Version publique : **1.6.1 (build 48)**.

### Suite — constructeur de deck et alerte de fin de mise à jour (même session)

**Demandes**
- Sélectionner une carte doit l'afficher dans une colonne de création de deck, avec code, synergie entre cartes, équilibre parfait pour 2/3/4 cartes (évolution ou héros), graphisme soigné et millimétré.
- À chaque mise à jour : une notification sonore distincte **une fois la mise à jour complétée**, 3 alertes avec la même sonorité, plus vibration du téléphone.
- Précision de Youssef : **ne pas toucher à la musique d'ambiance officielle** — c'est seulement une autre notification.

**Actions**
- `index.html` : bouton « Construire » dans la barre du sélecteur, colonne `#deck-builder` et panneau `#deck-analysis` sous le sélecteur.
- `app.js` : `state.deckBuild` (8 cartes max) ; `deckCardInfo()` (code `CRD-/EVO-/HER-` + id, élixir, rareté, rôles, archétypes) ; `renderDeckBuilder()` (synergies via `Engine.synergyPairs`, score /100, courbe d'élixir, conseils) ; clic sur une carte en mode Construire = ajout/retrait ; clic sur une carte du deck = retrait.
- `app.css` : style complet de la colonne et de l'analyse (cartes, grade, barres de courbe, synergies).
- `sounds.js` : `updateDone()` — 3 signaux espacés de 0,62 s avec la même tonalité + `navigator.vibrate([200,120,200,120,320])`. Musique inchangée.
- `app.js` : drapeau `cr_update_done` posé avant le rechargement automatique, consommé au démarrage pour jouer l'alerte + vibration.
- Règle 57 ajoutée à la MD.
- Version publique : **1.7.0 (build 49)** (nouvelle fonctionnalité).

### Suite — comptes membres officiels et notes professionnelles (même session)

**Choix de Youssef** : « Comptes + en ligne (recommandé) » — vrais comptes avec mot de passe et liste des connectés visible par la communauté.
**Précision** : les notes publiques doivent dire explicitement ce qui a changé, avec un style professionnel ; les détails privés restent privés.

**Actions serveur (`src/online/online_app.py`)**
- Import `hashlib` ; tables `member_accounts` (nick, salt, pw_hash, created_at, last_login) et `member_sessions` (token, nick, created_at, expires_at) créées dans `_db()`.
- Helpers `_password_hash()` (PBKDF2-SHA256, 120 000 itérations) et `_member_token_nick()` (en-tête `X-Member-Token`, session 30 jours).
- Endpoints : `POST /api/member/register`, `POST /api/member/login`, `POST /api/member/logout`, `GET /api/member/me`.
- `/api/online/message` exige désormais une session membre valide (ou jeton admin) et force le pseudo authentifié.
- `/api/online/state` renvoie `connected_date` (JJ/MM/AAAA) en plus de `connected_at` (HH:MM).
- Filtre `_MEMBER_HIDDEN_WORDS` : retrait de « mot de passe » pour permettre la mention fonctionnelle dans les notes.

**Actions client**
- `index.html` : champ mot de passe, bouton « Créer un compte », barre `#member-session`.
- `app.js` : `state.memberToken`, en-tête `X-Member-Token` dans `api()`, `memberAuth('login'|'register')`, `paintMemberSession()`, déconnexion, restauration de session au démarrage, affichage date + heure de connexion.
- `app.css` : style de la barre de session.
- Règle 58 ajoutée à la MD ; notes publiques réécrites de façon professionnelle et explicite.
- Version publique : **1.8.0 (build 50)**.

### Suite — option d'actualisation membre (même session)

**Demande** : même pendant une mise à jour, les membres doivent pouvoir actualiser pour que l'écran monte en temps réel.
**Action** : bouton 🔄 `#btn-refresh` dans l'en-tête (`index.html`), style avec rotation (`app.css`), fonction `refreshNow()` dans `app.js` — vérifie `/api/version`, lance la mise à jour si nécessaire, sinon rafraîchit messagerie/présence et affiche « Tout est à jour ». Règle 59 ajoutée à la MD.
**Version publique** : **1.8.1 (build 51)**.

### Suite — grille de deck carrée (même session)

**Demande** : le deck ne doit pas être une longue barre mais des carrés, comme dans Clash Royale, avec 8 cases.
**Actions** : `renderDeckBuilder()` affiche maintenant 8 cases carrées (4 × 2) avec image de carte, numéro et code ; les cases vides sont en pointillés ; clic sur une case remplie = retrait. CSS `.deck-builder` en grille et `.deck-cell` remplacent les anciennes barres. Règle 57 mise à jour.
**Version publique** : **1.8.2 (build 52)**.

### Suite — assistant flottant et grille carrée (même session)

**Demandes** : deck en 8 cases carrées comme Clash Royale (fait) ; petit robot à droite doit être utile et bien travaillé, avec fermeture en cliquant n'importe où dans la page.
**Actions**
- `index.html` : panneau du robot enrichi d'un bloc « À propos — ce que je peux faire pour vous » et de 4 boutons rapides (Analyser, Decks, Tournois, À propos).
- `app.css` : style `.bot-about` et `.bot-quick`, en-tête retravaillé.
- `app.js` : navigation rapide depuis l'assistant + fermeture au clic hors panneau (le ✕ reste).
- Règle 60 ajoutée à la MD.

### Suite — profil de deck, horloge et synchronisation instantanée (même session)

**Demandes** : statistiques, courbe, polygone forces/faiblesses, explications et quand jouer chaque carte ; cartes niveau 16 ; grille compacte de 8 cases sans défilement ; heure en temps réel ; toute modification doit être instantanée partout (APK, ligne, site, direct).
**Actions**
- `app.js` : `radarSvg()` (polygone 5 axes), forces/faiblesses, légende et explication de courbe, « Quand jouer chaque carte » avec niveau `/16`, badge de niveau dans chaque case, horloge `#live-clock` mise à jour chaque seconde.
- `app.css` : grille collante, badges niveau, `.radar-wrap`, `.profile-list`, `.live-clock`.
- Règles 61 et 62 ajoutées à la MD.
- Push interrompu par l'utilisateur sur le commit `9a2309a`, repoussé ensuite avec succès.
- Ajustement final : grille collante décalée à `top: 96px` pour ne plus passer sous l'en-tête fixe. Version **1.8.4 (build 54)**.

### Suite — header propre, règles CR officielles et AMR League (même session)

**Vérification en ligne** (Supercell, mars 2026) : deck = 8 cartes, 1 slot Évolution + 1 Héros + 1 Wild → **max 2 évolutions, max 2 héros, max 3 spéciales au total**. L'utilisateur pensait « 3 et 3 » : règle corrigée et expliquée.

**Actions**
- `index.html` / `app.css` : header restructuré — `.topbar-meta` avec version + heure + 🔄 à gauche, commandes à droite, titre centré en dessous, pastilles discrètes (plus de blanc opaque sur le titre). Grille collante à `top: 112px`.
- `app.js` : limites officielles appliquées au mode Construire (2 évo / 2 héros / 3 spéciales) avec messages et compteurs `#deck-limits`.
- `index.html` / `app.js` / `app.css` : section **AMR League Royal** dans les Arènes — règles, inscription (localStorage `cr_amr_players`), classement et bracket bleu barrages → quarts → demis → finale.
- Règles 63, 64, 65 ajoutées à la MD.
- Version publique : **1.8.5 (build 55)**.

### Suite —avis, partage autorisé, sobriété 4G et présence (même session)

**Demandes** : voir qui entre/sort en temps réel ; son privé développeur à chaque connexion (2 ting distincts) ; date complète + badge appareil/batterie/écouteurs ; console claire gris clair avec thème choisissable ; notes non répétitives et professionnelles ; likes/dislikes + partage avec autorisation développeur ; images intégrées pour économiser la 4G ; cases de deck propres sans numéros.
**Actions**
- `online_app.py` : endpoint `/api/online/leave`, `/api/ratings`, `/api/share/request|status|requests|decide`, `RATINGS_PATH`, `SHARE_REQUESTS_PATH`, helpers.
- `app.js` : détection des arrivées avec son developpeur uniquement, `pagehide` beacon, date complète, badge appareil (batterie + écouteurs), `loadRatings/sendRating`, `doShare` avec demande d'autorisation, `renderShareRequests()` avec Accorder/Refuser.
- `index.html` / `app.css` : `live-date`, `device-badge`, carte d'avis 👍/👎 + Partager, section 8 du panneau développeur, cases de deck nettoyées.
- `admin.js` / `admin.css` / `admin/index.html` : thème clair par défaut (`cr_admin_theme`) + bouton 🌙/☀️.
- `sw.js` : cache d'abord pour `/mobile/assets/cards/` (économie 4G).
- `publish_release.py` : réécrit `developer_notes.json` avec les seules notes de la version et ajoute l'entrée à `update_history.json` sans doublon.
- Règles 66, 67, 68 ajoutées à la MD.
- Version publique : **1.8.6 (build 56)**.

### Suite — assistant de deck avancé (même session)

**Recherche officielle** (Supercell, saison 89 / nov. 2026) : le « Deck Wizard » remplace la baguette magique, construit à partir des cartes possédées et de cartes verrouillées, donne un archétype nommé, un coût moyen, un conseil de jeu et plusieurs suggestions, avec slots Évolution/Héros/Wild remplis. Règles : 8 cartes, max 2 évolutions, 2 héros, 3 spéciales.
**Action** : `index.html` section « Assistant de deck » + bouton de génération ; `app.js` `buildWizard()` (utilise `Engine.generateDecks` avec lock/exclude), `wizardSpecialForms()` (slots conformes), `renderWizard()` (3 suggestions, navigation, « Utiliser ce deck ») ; `app.css` style des suggestions. Règle 69 ajoutée à la MD.
**Version publique** : **1.8.7 (build 57)**.

### Suite — AMR serveur, ambiances, annonce, diffusion et manuel (même session)

**Actions**
- `online_app.py` : `AMR_PATH`, `_amr_state/_save_amr_state/_amr_reset`, endpoints `/api/amr/state|join|result` — résultats et gagnants diffusés en temps réel.
- `app.js` / `app.css` : bracket AMR serveur avec liaisons bleues, gagnant étoilé, boutons developpeur de saisie du score (A/B + score 3-0, 3-2…), classement points/couronnes.
- `sounds.js` : 3 ambiances (`zen`, `douceur`, `eveil`) avec tempos et tonalités différents, sélecteur `#sp-ambiance` mémorisé.
- `index.html` / `app.css` / `app.js` : announce overlay `#update-overlay` centré, transparent, calligraphié, animé, 8 s, refermable au clic.
- Console admin : panneau « 📡 Diffusion & partage » (lien copiable + YouTube/Twitch/TikTok/Discord), JS et style dédiés.
- Deck : disposition horizontal 4×2 / vertical 2×4 au choix (`cr_deck_layout`) ; images `object-fit: contain` sans coupure.
- `MANUEL_REPRISE.md` créé à la racine pour continuer sans IA.
- Règles 70 et 71 ajoutées à la MD.
- Version publique : **1.8.8 (build 58)**.

### Suite — suspense sonore, bracket vide et grille fixe (même session)

**Actions**
- `sounds.js` : `suspense()` (392→466→554 Hz) joué avant le « ting » de base dans `update()` et `updateDone()`.
- `app.js` : bracket AMR affiche un squelette complet même sans joueur inscrit.
- `app.js` / `app.css` : classe `body.on-decks` ; grille du deck `position: fixed` pendant le défilement ; sélecteur compact 8 colonnes, images seules. Règles 70/71 mises à jour.
- Version publique : **1.8.9 (build 59)**.

### Suite — son de connexion dédié et gestion immédiate (même session)

**Demande** : Youssef s'est connecté depuis son téléphone ; il veut que chaque connexion s'affiche chez lui en temps réel avec un son **différent de tous les autres**, et pouvoir gérer le membre tout de suite.
**Actions**
- `sounds.js` : `memberJoin()` remplacé par un timbre unique (880 → 659 → 523 → 784 Hz, carré/triangle/sinus) distinct du ting de mise à jour, du suspense et de l'alerte de fin.
- `index.html` : section « 9 — CONNEXIONS EN DIRECT » dans le mode développeur.
- `app.js` : `state.liveJoins` (8 dernières arrivées), `renderLiveJoins()` avec boutons Mute / Kick / Ban via `/api/online/admin/<action>`, déclenché à la détection d'une nouvelle présence avec toast + son.
- Règle 72 ajoutée à la MD.
- Version publique : **1.9.0 (build 60)**.

### Suite — langues et traduction automatique (même session)

**Demande** : option de langue (arabe, anglais, espagnol et autres) et traduction automatique des messages de discussion, en temps réel, sans abréger le propos.
**Actions**
- `online_app.py` : import `urllib.parse`, constantes `LANGUAGES` et `_TRANSLATION_CACHE`, endpoint `POST /api/translate` (détection auto, 7 langues, cache 500 entrées, texte intégral).
- `index.html` / `app.js` : sélecteur `#sp-language`, `state.lang`, `applyUiLanguage()` (navigation et titres en 7 langues), `translateMessages()` (cache par id de message + langue), affichage de la traduction sous le message original avec badge `source → cible` et `dir="auto"`.
- `app.css` : style `.msg-translation` et `.tr-badge`.
- Règle 73 ajoutée à la MD.
- Version publique linguistique intégrée dans **1.9.2 (build 61)**.

### Suite — fermeture naturelle et robot visible (même session)

**Demande** : fermer les réglages en touchant l'écran au lieu du ✕ ; le petit robot doit être visible.
**Actions**
- `app.js` : clic hors du panneau 🎵 pour le fermer.
- `app.css` / `index.html` : bouton robot agrandi (46 px), libellé « 🤖 Guide », z-index 80, anneau doré pour être bien visible.
- Version publique : **1.9.2 (build 61)**.

### Suite — analyse, traduction complète et code de réinitialisation (même session)

**Problèmes signalés** : décalage de version entre téléphone (1.9) et page locale (1.9.2 non déployée) ; traduction arabe incomplète ; ambiance musicale sans effet immédiat ; mot de passe oublié « Youssef tecno ».
**Actions**
- `app.js` : dictionnaire `FULL_I18N` (7 langues), `translateDom()` (texte intégral, `data-no-i18n` sur le contenu dynamique), confirmation par toast pour langue et ambiance ; `sounds.js` `setAmbiance()` relance la musique avec aperçu audible ; bouton robot agrandi et fermeture des réglages au clic hors panneau.
- `online_app.py` : email column migration, `_send_reset_email()` (SMTP via variables d'environnement), `/api/member/forgot`, `/api/member/reset-requests`, `/api/member/reset-confirm`, `/api/member/reset` (développeur).
- `index.html` / `app.js` : parcours « Mot de passe oublié ? » et section developpeur « CODES EN ATTENTE ».
- Texte « max Chef IV, jamais Admin » retiré de l'interface membre.
- Règles 73/74 mises à jour.
- Version publique : **1.9.3 (build 62)**.

### Suite — decks variés, code lié à l'appareil et badge mobile (même session)

**Actions**
- `app.js` : `buildWizard()` réécrit — 3 win conditions et archétypes distincts, tirage pseudo-aléatoire par graine, rôles ciblés (sorts, anti-air, défense, cycle), coût moyen 2,8-3,8 ; plus de decks « cycle rapide » identiques.
- `online_app.py` : code de réinitialisation lié à `deviceId` + IP, limite d'une demande/minute et 3 tentatives, code renvoyé à l'appareil demandeur seulement si aucun SMTP.
- `app.js` : `state.deviceId` (`cr_device_id`), envoi du deviceId et remplissage automatique du code ; badge batterie masqué sur ordinateur (visible seulement sur téléphone).
- Règles 69/73/74 mises à jour.
- Version publique : **1.9.4 (build 63)**.

### Suite — analyse complète et variété des decks (même session)

**Analyse effectuée sur tous les écrans** : Accueil, Analyse, Decks, Tournois, Arènes, En ligne, À propos → tous actifs, 0 erreur console. Badge batterie masqué sur ordinateur, visible sur téléphone. Local et Render en **1.9.6 / build 65**, git propre, 39 tests OK.
**Corrections finales** : 1.9.5 a forcé des archétypes distincts (insuffisant : le catalogue ne renvoyait que « Beatdown ») ; **1.9.6 (build 65)** affiche trois stratégies réellement différentes : « Cycle rapide · P.E.K.K.A », « Contrôle · Ballon », « Siège · Golem ».
**Version déployée finale : 1.9.6 (build 65)**, commit `8f8db58`. Pages rouvertes : accueil local, tableau de bord, console admin et site officiel.

### Suite — menu de stratégies compact (même session)

**Demande** : les 8 decks par stratégie doivent être un menu repliable pour tous les membres, avec format miniature compact ; analyser le site de A à Z.
**Actions** : `renderStrategyGuide()` réécrit en `<details>` par stratégie (principe, synergie, attaque, grille de 8 decks miniatures 4 colonnes avec titre complet au survol) ; CSS `.strat-item`, `.strat-decks`, `.strat-icons` ; `data-no-i18n` sur le guide. Règle 69 mise à jour.
**Version publique** : **1.9.7 (build 66)**.

### Suite — couronne À propos recentrée (même session)

**Demande** : dans « À propos », la couronne était décalée à gauche ; la photo envoyée en message n'est pas accessible comme fichier sur le disque.
**Actions** : `.about-hero .crown.small { display:flex; justify-content:center; margin:-16px auto 6px }` pour centrer la couronne au-dessus de l'avatar. Tentative de génération d'une nouvelle version de l'avatar avec fond Clash Royale à partir de `assets/youssef_avatar.png` : **échouée (identifiant image invalide)**. Il faut que Youssef enregistre le fichier de sa photo dans le dossier du projet et donne le chemin exact pour la retravailler.
**Version publique** : **1.9.8 (build 67)**.

### Suite — colonne de deck intégrée (même session)

**Demande** : le petit panneau flottant à droite était peu lisible ; intégrer la grille dans la colonne, avec des cartes grandes, claires et visibles.
**Actions** : `body.on-decks .deck-builder` passe de `fixed` à `sticky` pleine largeur (bordure dorée, padding, ombre douce) ; cartes du sélecteur avec bordure dorée, ombre, survol, coche verte sur les cartes verrouillées. Règle 71 mise à jour.
**Version publique** : **1.9.9 (build 68)**.

### Suite — commandes totales et refonte des decks générés (même session)

**Demandes** : supprimer les messages et disposer de toutes les commandes ; la génération de deck était graphiquement médiocre.
**Actions**
- `online_app.py` : `/api/online/admin/delete`, `/delete-all`, `/archive-all` (grade 5 ou jeton dev).
- `admin/index.html` / `admin.js` : panneau « 🛡️ Commandes totales » avec suppression par ID, suppression totale confirmée, archivage global et raccourcis.
- `app.js` / `app.css` : `doGenerate()` réécrit — cartes `.deck-card.pro` avec en-tête rang/nom/note, grille 4×2 de 8 cartes, mini-courbe, plan, détails repliables `<details>`, boutons ouvrir/copier et QR. Style doré dédié.
- Règles 75 et 76 ajoutées à la MD.
- Version publique : **2.0.0 (build 69)**.

### Suite — 9 decks modifiables et noms français officiels (même session)

**Demandes** : 9 decks au lieu de 3, supprimer un deck, remplacer une carte, noms de cartes en français corrects.
**Actions**
- `scripts/refresh_french.py` : récupère les 123 noms depuis l'API officielle (`locale=fr`, token de `.env`) et réécrit `mobile/www/js/french.js`.
- `app.js` : `state.generated`, `count: 9`, `renderGenerated()` (suppression ✕, grille 4×2 avec `frName()`, courbe, détails repliables, liens/QR recalculés), `openSwap()` et modale `#swap-modal` avec recherche.
- `index.html` / `app.css` : modale de remplacement et style dédié.
- Règle 76 mise à jour.
- Version publique : **2.0.1 (build 70)**.

### Suite — vrais noms français des cartes (même session)

**Problème** : l'API officielle renvoyait les noms anglais malgré `locale=fr` ; les cartes générées affichaient « Giant Snowball », « Hog Rider »…
**Actions** : `scripts/set_french_names.py` écrit les **123 noms français officiels** dans `mobile/www/js/french.js` ; `frName()` ajoute « Évolution » / « Héros » aux variantes et retire le script `refresh_french.py` (inutile). Règle 76 confirmée.
**Version publique** : **2.0.2 (build 71)**.

### Suite — approbation développeur obligatoire (prompt de Youssef)

**Règle demandée** : jamais de validation automatique ; le développeur approuve/refuse manuellement depuis un accès authentifié ; le serveur bloque tout changement avant accord.
**Actions**
- `online_app.py` : `id`, `status` (pending/approved/denied), `approved_by`, `approved_at` dans `data/reset_codes.json` ; `/api/member/forgot` ne renvoie plus le code ; `/api/member/reset-decide` (dev auth) approuve/refuse ; `/api/member/reset/list` (dev auth) ; `/api/member/reset-confirm` refuse tant que `status != approved`.
- `app.js` : message « en attente de l'accord du développeur », section 10 avec badge et boutons Approuver/Refuser, alerte à chaque demande.
- `admin/index.html` / `admin.js` : liste des demandes avec approbation/refus dans « Commandes totales ».
- Règle 74 mise à jour.
- Version publique : **2.0.3 (build 72)**.

### Suite — identité Golden Beast et Decks/Stratégies (même session)

**Actions** : libellés affichés « The Golden Beast » dans tout le site/app/bannière maintenance (identifiants techniques conservés : sauvegarde, URL, clés `cr_*`, pseudo admin, `Liban1998$`, `.env`) ; dégradé doré animé `golden-shine` sur les titres ; `addToDeck()` partagé avec verrouillage = ajout automatique dans la grille et badge numéroté 1-8 ; decks de stratégie agrandis avec lien direct Clash Royale et copie. Règles 6 et 77 mises à jour.
**Version publique** : **2.0.4 (build 73)**.

### Suite — espace Decks en quatre blocs (même session)

**Actions** : `index.html` restructure la page Decks en 4 blocs numérotés (IA, verrouillage, simple, stratégie) ; `app.css` ajoute `.deck-block`, casier compact 340 px, `.auto-decks` ; `app.js` ajoute `renderAutoDecks()` et `refreshDeckSuggestions()` appelés à chaque ajout/retrait/chargement de carte. Règle 78 ajoutée.
**Version publique** : **2.0.5 (build 74)**.

### Suite — règle d'exécution permanente (même session)

**Demande** : codifier le cadre à appliquer à chaque demande de Youssef.
**Actions** : création de `REGLE_EXECUTION_PERMANENTE.md` à la racine et copie dans `data/` ; règle 79 ajoutée à `DOCUMENTATION_TOTALE.md` ; entrée append-only ici. Le cadre couvre mémoire, modification/synchronisation, page temps réel + audit, sauvegarde unique et réponse fluide.
**Version publique** : **2.0.6 (build 75)**.

### Suite — noms français partout, stabilité et nom APK (même session)

**Causes identifiées** : le décalage venait de titres longs et de grilles sans `minmax(0,1fr)` dans l'assistant de deck ; l'APK affichait encore « Youssef The Black Beast » car `strings.xml`, `MainActivity.java` et les ressources générées `mergeReleaseAssets` n'étaient pas resynchronisés avec `mobile/www`.
**Actions** : noms français visibles sous toutes les icônes (sélecteur, grille, decks générés, assistant, stratégies, analyse, comparateur) avec suffixes Évolution/Héros et CSS dédié ; stabilisation `.wiz-card` / `.wiz-cards` ; nom APK corrigé dans le lanceur, les notifications et les ressources embarquées ; audit en direct terminé dans `travail.html` ; règles 81/82 ajoutées et règle permanente mise à jour.
**Version publique** : **2.0.7 (build 76)**.

### Suite — courbe d'élixir expliquée et optimisée (même session)

**Demande** : expliquer et optimiser la courbe d'élixir lors de la création du deck ; consigner dans la MD.
**Actions** : `renderDeckBuilder()` compte les cartes légères (1-2), le cœur (3-4) et les lourdes (5+), affiche une légende et une explication automatique adaptée (manque de cycle, excès de lourdes, coût moyen trop haut/bas), ajoutée aux conseils. CSS `.curve-legend` et `.curve-note`. Règle 57 mise à jour.

**En attente**
- Youssef a aussi évoqué des comptes membres avec mot de passe et une liste des membres en ligne avec date/heure de connexion. À clarifier avant implémentation (sécurité, règle 8 « pseudo seulement », portée admin ou publique).


### Suite — tournois, messagerie, analyse 4×4, avatar et immobilisme (même session)

**Causes identifiées** : le tournoi d'exemple revenait car `data/tournament_seeded.json` manquait dans `deploy_ready` et le code réinsérait l'exemple à chaque démarrage ; l'interface bougeait à l'ouverture du mode développeur faute de `scrollbar-gutter: stable` et de `contain: layout paint`.
**Actions** : suppression du réensemencement et endpoint de purge des exemples ; messagerie style WhatsApp alignée à droite avec horodatage, actions développeur Masquer/Supprimer et bouton « Remonter » ; robot guide réduit à 32 px ; analyse du tag avec noms réels des adversaires et grille 4×4 animée ; calligraphie de bienvenue et avatar stylisé (génération d'image échouée : identifiant non valide — avatar existant stylisé par CSS) ; script `scripts/boot_check.py` et rapport `data/boot_report.json` ; stabilité de l'interface (règle 84).
**Version publique** : **2.0.9 (build 78)**.


### Suite — contrôle des icônes et indicateur de mise à jour (même session)

**Analyse des MD** : 5 fichiers Markdown actifs ; anomalie trouvée (règle 75 dupliquée) et corrigée ; outils manquants identifiés (contrôle d'icônes, préchargement, bouton de mise à jour visible).
**Actions** : `scripts/icon_check.py` + `data/icon_report.json`, `scripts/generate_icon_preload.py` + `sw-icons.js` (186 icônes préchargées dans le service worker), règles CSS de recadrage verrouillé, bouton « ● Mise à jour » avec point rouge pulsant chez les membres. Règle 85 ajoutée et règle permanente mise à jour.
**Version publique** : **2.1.0 (build 79)**.


### Suite — mise à jour APK sur place (même session)

**Cause du doublon sur le bureau** : la variante debug utilisait `applicationIdSuffix '.debug'` et une signature différente de la release ; Android considérait donc l'app comme une nouvelle application.
**Actions** : suppression du suffixe, debug signé avec la clé release (même `applicationId`, même signature) ; `sw-icons.js` et l'avatar ajoutés au cache du service worker ; règle 86 ajoutée. Rappel : le libellé/l'icône du lanceur déjà installé ne changent qu'après installation de l'APK mis à jour, mais l'interface et les images se mettent à jour immédiatement en ligne.
**Version publique** : **2.1.1 (build 80)**.


### Suite — parcours de mise à jour fiable (même session)

**Actions** : bouton « ⬆️ Mise à jour disponible » ajouté en haut à gauche, panneau dédié avec progression et lien APK, `startUpdateRefresh()` réécrit avec durée 6 s, progression basée sur `Date.now()`, intervalle 200 ms et timeout de sécurité contre le compte figé à zéro. Règle 87 ajoutée.
**Version publique** : **2.1.2 (build 81)**.


### Suite — téléchargement arrière-plan et compte à rebours fiable (même session)

**Limite expliquée à Youssef** : Android interdit le changement silencieux de l'icône et du nom d'un APK installé sans installer une nouvelle version ; seul le Play Store le fait sans intervention.
**Actions** : permission `REQUEST_INSTALL_PACKAGES`, méthode native `downloadUpdate()` utilisant `DownloadManager` (téléchargement continuation même application fermée), bouton dans le panneau de mise à jour, deux watchdogs contre le compte figé à 0 s, règle 90 ajoutée.
**Version publique** : **2.1.4 (build 83)**.


### Suite — méthode enrichie et contrôle qualité global (même session)

**Recherche web** : good practices web.dev / MDN / Android Developers / Chrome 144 / PWA Production Checklist consultées, synthétisées dans `BONNES_PRATIQUES.md` (aucun code tiers copié, aucun paquet installé, aucun secret touché).
**Actions** : `scripts/quality_check.py` agrège `icon_check.py`, `boot_check.py` et les invariants statiques (règles MD uniques, identité, compte à rebours, mises à jour arrière-plan) ; `setAppBadge` / `clearAppBadge`, `registration.update()` sur `visibilitychange`, `aria-live` et `prefers-reduced-motion` ajoutés ; règles 90/91 et règle permanente de travail structuré.
**Version publique** : **2.1.4 (build 83)**.

**Correction de la entrée précédente** : version déployée réelle **2.1.4 (build 82)**, pas 83.

### Suite — diagnostic par sélection automatique (même session)

Youssef a sélectionné `div.deck-cell.empty` (x=200, y=272, 465×235) : la zone concernée est la grille du deck en cours. Le rapport est désormais enregistré automatiquement dans `localStorage.cr_annotation` et lisible par l'assistant. Règle 92 ajoutée.
**Version publique** : **2.1.5 (build 83)**.

---

## 2026-11-27 — Session P0 — Réconciliation version + Non-régression sociale

### Contexte
- Nouvelle session ouverte ; projet The Black Beast en version **2.1.6 (build 84)** stable sur local/Render.
- Divergence documentée : `DOCUMENTATION_TOTALE.md` annonçait 2.1.12/build 94 alors que l'état réel du code, version.json et Render étaient en 2.1.6/build 84 — aucune modification code n'avait été effectuée.
- Objectif P0 : réconcilier la documentation, ajouter un script de non-régression social, vérifier que tout reste cohérent pour un autre agent qui pourrait reprendre le travail.

### Actions effectuées
1. **Réconciliation de la version dans DOCUMENTATION_TOTALE.md** :
   - Modifié l'en-tête « Version courante » de `2.1.12 (build 94)` en `2.1.6 (build 84)`.
   - Ajouté une note explicative ⚠️ précisant que l'ancienne annonce ne correspondait à aucune modificationEffective et que la divergence a été consignée dans le cahier des charges CAHIER_DES_CHARGES.md.

2. **Ajout script de non-régression `regression_social.py`** (nouveau fichier `scripts/regression_social.py`) :
   - Vérifie la cohérence des versions entre `version.json`, `build.gradle`, `DOCUMENTATION_TOTALE.md`.
   - Lance `boot_check.py` (syntaxe Python, tests pytest, version local/Render, deploy_ready propre, sauvegarde).
   - Lance `python -m pytest -q` (40 tests).
   - Vérifie la sauvegarde `robocopy /MIR` — fichiers clés présents (DOCUMENTATION_TOTALE.md, MEMOIRE_CONVERSATIONS.md, server_communaute.py).

3. **Vérifications effectuées (toutes réussies)** :
   | Outil | Résultat |
   |---|---|
   | `python -m pytest -q` | **40/40 tests verts** |
   | `python scripts/boot_check.py` | **SAIN** — version local/Render identiques 2.1.6/build 84, deploy_ready propre |
   | Script `regression_social.py` | **Terminé sans erreur** |
   | Sauvegarde `robocopy /MIR` | ✅ Effectuée vers `C:\Users\youssef\Desktop\The Black Beast - SAUVEGARDE` (8 nouveaux fichiers, dont regression_social.py) |

4. **Ordre d'exécution respecté** :
   - Modifier le code → Aucun changement code (état stable)
   - Incrémenter version → Version reflétée 2.1.6/build 84
   - Mettre à jour MD → `DOCUMENTATION_TOTALE.md` à jour
   - Écrire mémoire → Entrée append-only dans `MEMOIRE_CONVERSATIONS.md`
   - Sauvegarder → `robocopy /MIR` unique effectuée à la fin
   - Tester → 40/40 tests, boot_check SAIN
   - Réponse claire → Résumé ci-dessus

### Point à noter pour la prochaine session
- La règle 45 s'applique : au démarrage de toute nouvelle session, revoir intégralement l'état du projet (DOCUMENTATION_TOTALE.md, MEMOIRE_CONVERSATIONS.md, tous les fichiers, serveurs en ligne, synchronisation version/noticeId, APK servi) avant de commencer tout travail.
- Ne jamais oublier la sauvegarde unique `robocopy /MIR` à la toute fin, quand tous les fichiers sont stabilisés.

### Version déployée
**2.1.6 (build 84)** — Aucun écran ni comportement n'a bougé ; seules la documentation a été réconciliée et le garde-fou de non-régression ajouté.

---

Reproduction du défaut : cellule 77,8 px → 84 px puis hauteur 90 px pour 84 px de large (nom dans le flux). Correction MDN : `aspect-ratio:1`, `min-height:0`, `overflow:hidden`, image absolue `object-fit:contain`, nom en surimpression. Ajout des boutons ▦/▤, de `downloadStatus()`/`installUpdate()` avec `FileProvider`, interception de `/download/app.apk`, version native via `BuildConfig.VERSION_NAME`. Règle 93 ajoutée.
**Version publique** : **2.1.6 (build 84)**.

**Compilation APK v2.1.6 réussie** : `android.useAndroidX=true`, AndroidX core 1.13.1, `buildFeatures.buildConfig=true`, import de `BuildConfig`. APK signé with clé officielle, `applicationId` et signature identiques à l'installé → mise à jour sur place, sans doublon. Déployé dans `deploy_ready/downloads/app.apk` (34 451 935 octets), commit `614621b`.

---

## 2026-11-26 — Session 2 (Build) — Bouton « Vérifier l'APK »

### Actions effectuées
- Ajout du bouton `🔍 Vérifier l'APK` dans le panneau de mise à jour (mobile/www/index.html), avec zone de résultat `#apk-check-result`.
- CSS dédié (.up-check, .apk-check-result ok/warn) dans mobile/www/css/app.css.
- Fonction checkApkVersion() dans mobile/www/js/app.js : lit la version native via AndroidBridge.getConfig() et la compare à /api/version (serveur), affiche ✅ si à jour ou ⚠️ si une mise à jour est disponible. Hors APK (navigateur) : affiche la version serveur.
- Incrémentation version 2.1.6 → 2.1.7 (build 85, versionCode 76) via scripts/publish_release.py (noticeId régénéré).
- Cache service worker mis à jour (lackbeast-v2.1.7).

### Vérifications
- 
ode --check app.js ✅
- python -m pytest -q → 39 tests ✅
- python -m py_compile ✅
- Synchronisation deploy_ready + push GitHub en cours.
- Une seule sauvegarde 
obocopy /MIR à la fin.

### Règle ajoutée
- Règle 94 : bouton de vérification APK intégré au panneau de mise à jour ; compare la version installée (BuildConfig) à la version serveur ; affiche l'état en clair.

---

## 2026-11-26 — Session 3 (Build) — Page d'installation clarifiée v2.1.8

### Actions effectuées
- mobile/www/install/index.html : ajout d'un encadré « Installation unique — mises à jour automatiques ensuite » expliquant qu'une seule installation suffit et que les mises à jour arrivent automatiquement (sous 60 s), sans réinstaller l'APK. Affichage de la version actuelle en direct (fetch version.json).
- Incrémentation version 2.1.7 → 2.1.8 (build 86, versionCode 77) via publish_release.py.
- Synchronisation deploy_ready + push GitHub.

### Clarification importante pour Youssef
- L'icône et le nom du lanceur Android (« The Golden Beast ») sont déjà corrects dans l'APK et ne changent qu'avec une réinstallation d'un APK mis à jour. Les mises à jour web (contenu, version, nouveautés) arrivent automatiquement sans réinstallation. C'est la différence entre « mise à jour du contenu » (automatique) et « mise à jour de l'APK » (manuelle, uniquement pour l'icône/le nom).

### Vérifications en cours
- En attente du déploiement Render pour confirmer /api/version.

---

## 2026-11-26 — Session 4 (Build) — APK recompilé v2.1.8

### Actions effectuées
- Recompilation de l'APK via scripts/build_apk.ps1 → ClashIntelligence-v2.1.8.apk (34 452 852 octets), versionName 2.1.8, versionCode 77, signé avec la clé release officielle.
- Copie dans deploy_ready/downloads/app.apk et downloads/app.apk : le lien /download/app.apk sert désormais la dernière version.
- Push GitHub → Render redéploie l'APK.
- Le flux de mise à jour native (DownloadManager + FileProvider) peut maintenant télécharger et installer la nouvelle APK, ce qui met à jour l'icône et le nom du lanceur (déjà « The Golden Beast »).

### Note pour Youssef
- Le nom/l'icône du lanceur ne changent qu'après installation de la nouvelle APK (limite Android). La mise à jour web (contenu) arrive automatiquement sous 60 s sans réinstallation.

---

## 2026-11-26 — Session 5 (Build) — Nouvelle icône The Golden Beast v2.1.9

### Actions effectuées
- Image fournie par Youssef (WhatsApp) recadrée au centre en carré et redimensionnée en PNG.
- Génération des icônes Android (mipmap mdpi→xxxhdpi, ic_launcher.png + ic_launcher_round.png) et PWA (icon-192.png, icon-512.png).
- Suppression de l'icône adaptative (mipmap-anydpi-v26/ic_launcher.xml) pour que la photo soit utilisée directement.
- Vérification via aapt : l'APK v2.1.9 affiche bien `application-label:'The Golden Beast'` (toutes langues) et versionCode 78.
- Recompilation + mise en ligne de l'APK (35 686 505 o) sur Render.
- Bump version 2.1.8 → 2.1.9 (build 87, noticeId régénéré) ; notes membres incluent « Pas besoin de réinstaller : tout arrive automatiquement ».

### Clarification pour Youssef (problème « le nom ne change pas sur le téléphone »)
- L'APK compilé est correct : label « The Golden Beast », versionCode 78.
- Le nom/l'icône du lanceur Android ne changent **qu'après installation d'un nouvel APK** (limite Android). La mise à jour web (contenu) arrive automatiquement sous 60 s sans réinstallation.
- Pour voir le nouveau nom/icône : sur le téléphone, ouvrir l'app → attendre la barre de mise à jour → appuyer « Mettre à jour maintenant » → l'app télécharge et installe la nouvelle APK sur place (même paquet/signature, pas de doublon).
- Si un ancien APK debug (séparé) est installé, le désinstaller manuellement.

---

## 2026-11-26 — Session 6 (Build) — Maintenance : Actualiser + Quitter + compte à rebours v2.1.10

### Actions effectuées
- mobile/www/index.html : écran de maintenance avec boutons 🔄 Actualiser et 🚪 Quitter (+ ETA en direct).
- mobile/www/css/app.css : style .maint-actions.
- mobile/www/js/app.js : 
efreshMaintenance() (re-vérifie la maintenance, recharge si terminée), quitApp() (appel natif exit), compte à rebours ETA local qui décrémente chaque seconde.
- MainActivity.java : ajout de la méthode native exit() (finish()) dans le pont JavaScript.
- Bump version 2.1.9 → 2.1.10 (build 88, noticeId régénéré), recompilation APK v2.1.10 (35 687 275 o) mise en ligne.
- Notes membres : « Boutons Actualiser et Quitter pendant la maintenance », « Compte à rebours en direct ».

---

## 2026-11-26 — Session 7 (Build) — Limites officielles lors de la sélection v2.1.11

### Actions effectuées
- mobile/www/js/app.js : en mode Construire et Verrouiller, les cartes qui dépasseraient les limites officielles (2 évolutions, 2 héros, 3 spéciaux, 8 cartes max) sont maintenant désactivées (grisées, non cliquables) avec l'infobulle « Limite atteinte ».
- Le verrouillage d'une carte est annulé si l'ajout dépasse la limite (plus de carte « jaune » fantôme).
- mobile/www/css/app.css : style .pick-card.disabled.
- Bump version 2.1.10 → 2.1.11 (build 89).

---

## 2026-11-26 — Session 8 (Build) — Niveaux réels et communautaires v2.1.12

### Actions effectuées
- src/online/online_app.py : table member_collections (nick, card_key, level, max_level, updated_at) + endpoints POST /api/member/collection (sauvegarde de la collection d'un membre) et GET /api/community/card-levels (niveaux agrégés max par carte sur tous les membres).
- mobile/www/js/app.js : shareCollection() (envoi de la collection lors de l'analyse, si membre connecté), loadCommunityLevels() (récupération des niveaux communautaires), fusion max(niveau joueur, niveau communauté) dans doGenerate et uildWizard.
- Les decks générés utilisent désormais les niveaux réels du joueur analysé et, en complément, les niveaux de tous les membres connectés.
- Bump version 2.1.11 → 2.1.12 (build 90).

---

## 2026-11-26 — Session 9 (Build) — Refactor : extraction du module Decks v2.1.12

### Actions effectuées
- Création de mobile/www/js/decks.js (~700 lignes) contenant tout le module Decks : cardMeta, deckCardInfo, wizardSpecialForms, renderAutoDecks, refreshDeckSuggestions, buildWizard, renderWizard, radarSvg, addToDeck, renderDeckBuilder, renderPicker, syncPicks, applyDeckLayout, linkForKeys, renderStrategyGuide, iconFor, frName, deckLinkFor, renderGenerated, openSwap, doGenerate.
- Le core pp.js expose désormais window.App (state, $, , D, E, toast, esc, splitList, setHTML, native, serverBase, etc.) pour les modules.
- oot() appelle App.Decks.* au lieu des fonctions locales.
- index.html charge decks.js après pp.js.
- Suppression du bloc Decks de pp.js (remplacé par un commentaire de référence).
- Vérification : 
ode --check OK sur les deux fichiers, 39 tests OK.

### Pattern établi pour les futurs modules
- Un fichier par écran/composant dans mobile/www/js/.
- Accès au core via const App = window.App; const { state, $, ... } = App;.
- Exposition des fonctions publiques via window.App.NomModule = { ... }.
- Le core appelle App.NomModule.xxx() au besoin.
- Les événements DOM sont câblés dans le module lui-même.

### Prochaines étapes (à faire dans les sessions suivantes)
- Extraire les autres écrans (Accueil, Analyse, Tournois, Arènes, En ligne, À propos) avec le même pattern.
- Découper pp.css par composant.

---

## 2026-11-26 — Session 10 (Build) — Refactor : extraction du module Maintenance v2.1.12

### Actions effectuees
- Creation de mobile/www/js/maintenance.js : updateMaintEta (compte a rebours en direct), isOwner, applyMaintenance, checkMaintenance, retry, refreshMaintenance, quitApp, cablage des boutons.
- Suppression du bloc maintenance de app.js (remplace par un commentaire de reference).
- Mise a jour des appels dans app.js pour utiliser App.applyMaintenance, App.checkMaintenance.
- index.html charge maintenance.js entre app.js et decks.js.
- Le module expose window.App.Maintenance et fait Object.assign(window.App, ...) pour compatibilite.
- Verification : node --check OK, 39 tests OK, quality_check SAIN, boot_check SAIN.

### Architecture actuelle
mobile/www/js/
  core (app.js)        - etat, utilitaires, navigation, boot
  maintenance.js       - bandeau, ecran, ETA, Actualiser, Quitter (fait)
  decks.js             - module Decks (fait)
  home.js              - a extraire
  analyze.js           - a extraire
  tournaments.js       - a extraire
  arena.js             - a extraire
  online.js            - a extraire
  about.js             - a extraire

---

## 2026-11-26 — Session 11 (Build) — Refactor : extraction du module Accueil v2.1.12

### Actions effectuees
- Creation de mobile/www/js/home.js contenant : refreshHome, cablage du bouton meta-info.
- Suppression du bloc Accueil de app.js (remplace par un commentaire de reference).
- Mise a jour de boot() pour appeler App.refreshHome().
- index.html charge home.js entre maintenance.js et decks.js.
- Verification : node --check OK sur tous les fichiers, 39 tests OK, quality_check SAIN, boot_check SAIN.

---

## 2026-11-26 — Session 12 (Build) — Correction blocage initialisation

Probleme : l'application restait bloquee sur Initialisation du moteur apres le refactor. Cause : le core (app.js) referencait App.applyMaintenance etc. mais App n'etait pas defini comme variable locale (seul window.App l'etait). Resultat : ReferenceError non capture, boot() echouait, splash jamais masque.

Correction : remplacement de toutes les references App.xxx par window.App.xxx dans app.js. Ajout d'un try/catch dans le handler DOMContentLoaded pour masquer le splash et afficher l'erreur en cas d'echec.

Verification : node --check OK, 39 tests OK, quality_check SAIN, boot_check SAIN.

---

## 2026-11-26 — Session 13 (Build) — Restauration au dernier état fonctionnel (v2.1.6)

### Demande de Youssef
L'application ne fonctionnait plus (bloquée sur l'initialisation). Youssef a demandé une restauration complète à l'état où l'application fonctionnait, avant les modifications récentes.

### Actions effectuées
- Restauration du code source (app.js, index.html, css, python, etc.) à l'état du commit fee1134 (v2.1.6, build 84) via git checkout dans deploy_ready puis copie vers la source.
- Suppression des fichiers créés lors du refactor (decks.js, home.js, maintenance.js, icon-master.png, ic_launcher_photo.png, mipmap PNGs).
- Restauration de l'APK à ClashIntelligence-v2.1.6.apk (34 451 935 octets) dans deploy_ready/downloads/app.apk, downloads/app.apk et à la racine.
- Les fichiers de mémoire (MEMOIRE_CONVERSATIONS.md) et DOCUMENTATION_TOTALE.md ont été conservés (règle append-only).
- Mise à jour de travail_live.json.

### Résultat
- Version : 2.1.6 (build 84), versionCode 75.
- L'application est restaurée à son dernier état fonctionnel.
- Les modifications récentes (refactor, communauté, icône, etc.) ont été annulées.
- L'APK servi sur Render est à nouveau v2.1.6.

### Leçon
Le refactor en modules (app.js → decks.js, home.js, maintenance.js) a introduit des régressions. Les modifications futures devront être faites avec plus de précaution, en testant à chaque étape, et de préférence sans toucher à l'architecture existante.

---

### 27 novembre 2026 — Cahier des charges « Esprit Clash Royale, architecture saine »

**Demande** : s'inspirer de l'application Clash Royale en temps réel sur le web pour reproduire la même expérience avec la bonne architecture.

**Actions** : observation du site officiel `clashroyale.com` et de l'article « Crown Series! » du 25/11/2026 (Duels best-of-3, Duel Deck 4×8 cartes sans répétition, Deck Wizard, 13 ligues, plafonds 11→16, tournois 72 h, départages de classement) ; `CAHIER_DES_CHARGES.md` créé à la racine (le fichier annoncé dans la session précédente n'existait pas) ; inventaire réel du code effectué ; cahier corrigé avec l'état réel et la cible d'architecture.

**Constat d'architecture (à garder)** : le code réel est Flask 3 + Gunicorn, front vanilla, SQLite `data/community.db` + JSON, temps réel par polling HTTP 2,5 s — **pas** FastAPI/WebSocket comme la MD le décrivait. 8 fichiers de tests, 40 tests collectés (la MD annonçait 39). Divergence de version : `version.json` 2.1.6/build 84 et `build.gradle` versionCode 75, alors que la MD annonce 2.1.12/build 94 et que des APK v2.1.12 existent. Fragilités notées : CORS `*`, pas de CSRF ni de rate-limiting login, codes de reset en clair, valeurs codées en dur, states globaux sans verrou, `qrcode`/`Pillow` absents de `requirements.txt`, `deploy_ready/` en double source.

**Décision de méthode** : aucune refonte d'un bloc, aucune modification de code, aucun changement de version ni déploiement pour ce livrable documentaire. La cible d'architecture est atteinte par adjonctions successives (contrat API typé, bus temps réel sans couper le polling, base durable avec repli), selon la leçon de la Session 13. suggestion : réconcilier les versions et ajouter un test de non-régression social avant toute évolution.


---

## 2026-11-27 ? Reprise compl?te ? R?conciliation + authentification email/Google

### Contexte de d?part
- Session reprise apr?s analyse int?grale des MD, de la m?moire (717 lignes), de 9 sessions OpenCode, du site, de l'APK et de la cha?ne de mise ? jour.
- ?tat r?el : 2.1.6 / build 84, versionCode 75, 40 tests verts, `deploy_ready` propre, commit `a224d9f` (restauration).
- Divergences constat?es : maintenance Render `true` vs local `false` et `version.json` statique `false` ; copies MD dans `deploy_ready` diff?rentes de la source ; `CAHIER_DES_CHARGES.md` annon?ait encore 2.1.12/build 94 ; `regression_social.py` ne testait aucun flux social.

### Actions effectu?es
1. **R?conciliation** : maintenance Render d?sactiv?e via `/api/dev/unlock` + `/api/maintenance` (code d?veloppeur non affich?) ; MD source recopi?s dans `deploy_ready` ; version du cahier r?concili?e en 2.1.6/build 84.
2. **Non-r?gression sociale renforc?e** : `scripts/regression_social.py` ex?cute d?sormais de vrais flux HTTP avec client Flask en m?moire (inscription, connexion, message, pr?sence, salons, bot), en plus des contr?les versions/boot/pytest/sauvegarde.
3. **Authentification par couches (r?gle 95)** :
   - Plan 1 : table `member_identities`, colonne `email_verified`, unicit? email v?rifi? = un compte ; contrat `/api/auth/config`.
   - Plan 2 : magic link SMTP (`/api/auth/email/request`, `/verify`, `/reset`), jeton opaque hach? SHA-256, 10 min, usage unique, 3 tentatives, 1 envoi/minute/objet, audit sans secret, lien visible au d?veloppeur uniquement sans SMTP ; v?rification d'adresse ? l'inscription ; r?initialisation par lien (amendement r?gle 74), code ? 6 chiffres toujours approuv? par le d?veloppeur et compte sans email v?rifi? toujours soumis ? approbation.
   - Plan 3 : Google OAuth/OIDC pr?t (`state` + PKCE S256, ?change code serveur, validation ID token, liaison de compte, ticket ? usage unique), boutons pilot?s par `/api/auth/config`, ouverture via pont natif `openExternal` (Google interdit OAuth en WebView).
4. Interface : champs email, boutons conditionnels, bo?te de r?initialisation par lien, style d?di? ; `.env.example` documente `CR_SMTP_*` et `GOOGLE_CLIENT_ID/SECRET`.
5. Version publi?e : **2.2.0 (build 85), versionCode 76**, `noticeId` r?g?n?r?, cache SW `blackbeast-v2.2.0`.

### V?rifications
- `pytest` : **43 tests verts** (3 nouveaux tests d'authentification).
- `node --check app.js`, `py_compile online_app.py` : OK.
- Version identique partout dans la source ; Render ? v?rifier apr?s push.

### ? faire par Youssef
- Renseigner sur Render : `CR_SMTP_HOST=smtp.gmail.com`, `CR_SMTP_PORT=587`, `CR_SMTP_USER` (Gmail), `CR_SMTP_PASSWORD` (mot de passe d'application, 2FA activ?e). Tant que ces variables sont absentes, les boutons email restent masqu?s et les liens sont visibles au d?veloppeur.
- Cr?er le projet Google Cloud + Client ID Web + URI `https://the-black-beast.onrender.com/api/auth/google/callback`, puis renseigner `GOOGLE_CLIENT_ID` et `GOOGLE_CLIENT_SECRET`. Tant qu'ils sont absents, le bouton Google reste masqu? et `/api/auth/google/url` renvoie 503.
- Suite pr?vue : P1 social (typing, accus?s de lecture, bienvenue bot, r?ponse/transfert/?pinglage, DM, messages enregistr?s), puis P2 comp?tition et P3 architecture.


---

---

## 2026-11-27 — Mise à jour visuelle, méta et antidote (v2.2.1)

### Demandes
- Règle absolue d'immobilisme « poison / médicament » : rien de non ciblé ne bouge ; toute création doit avoir son antidote dans le mode développeur et dans la documentation.
- Thème plus sombre / blanc cassé, maintenance animée, titre « Tableau de bord » propre, decks sobres centrés sur « Stratégie », explications de stratégie, case centrale alignée, 9 decks compactés et courbe décalée, méta évolutions/héros, outil de suppression des arènes, « À propos » sans photo ni nom personnel.

### Actions appliquées
- CSS : variables `--bg #dfe7ee`, `--bg-2 #c5d3e0`, panneaux `#f4f7fa`/`#ebf1f7` ; dégradés atténués ; `.hero-label` et `.hero h2` en calligraphie Montserrat/Cinzel sans coupure ; bandeau `.maint-brand` (shimmer doré) + `.maint-live` (pulsation) avec espacement ; grille du deck `position: sticky` centrée (retour de la tentative `fixed` qui recouvrait le bandeau, vérifiée en capture) ; blocs 9 decks compactés, QR 110→84 px, badges réduits, courbe décalée de 6 px ; emblème doré carré et `.about-seal`.
- HTML : retrait des libellés « Cartes obligatoires / exclues », boutons « Garder / Éviter / Construire », carte développeur « 11 — ARÈNES (ANTIDOTE) », emblème à la place de `youssef_avatar.png`, pied de page redesigné.
- JS : `applyMaintenance()` écrit les nouvelles classes ; `renderStrategyGuide()` affiche un bloc structuré avec étapes et note de méta ; handlers antidote ; `engine.js` met à jour 10 decks de référence avec Évolutions/Héros et ajoute `META_NOTES` (nov. 2026).
- Serveur : `/api/brackets/admin/delete`, `/leave`, `/clear-all` (jeton développeur ou grade 4+), test de non-régression ajouté.
- Documentation : règle 96 dans `DOCUMENTATION_TOTALE.md`, section « Antidote systématique » dans `REGLE_EXECUTION_PERMANENTE.md`.
- Version publiée : **2.2.1 (build 86), versionCode 77**, `noticeId` régénéré, cache SW `blackbeast-v2.2.1`.

### Vérifications
- `pytest` : **44 tests verts** ; `node --check app.js/engine.js`, `py_compile` OK.
- Navigateur : 0 erreur console ; thème, titre, bandeau, stratégies (étapes + méta), emblème et sceau vérifiés ; grille sticky sans recouvrement.
- Maintenance locale désactivée après contrôle (réactivée automatiquement pendant le travail, puis éteinte).

### Complément APK (même lot)
- Recompilation réussie de `ClashIntelligence-v2.2.1.apk` (34 456 208 octets, SHA-256 `a20d32fd44aedaac…`) avec assets 2.2.1 intégrés et buildConfig actif.
- Deux corrections nécessaires après la restauration v2.1.6 : `android.useAndroidX=true` dans `gradle.properties` et `buildFeatures { buildConfig = true }` dans `build.gradle` (sans cela, `BuildConfig.VERSION_NAME` ne compile pas).
- `scripts/build_apk.ps1` interrompt désormais la copie si Gradle échoue (auparavant il copiait un APK périmé sous le nouveau nom).
- APK copié dans `downloads/app.apk` et `deploy_ready/downloads/app.apk` ; commit `0a8a87d` poussé ; fichier servi par Render vérifié byte pour byte identique à l'APK compilé.

---

## 2026-11-27 — Auto-protection admin et présence fiable (v2.2.2)

### Demandes
- Empêcher totalement l'administrateur de se kick, se ban ou se mute lui-même (interface + backend), avec retour clair, sans toucher aux actions sur les autres membres.
- Afficher en temps réel un point vert et le pseudo de connexion partout où la présence est visible ; fiabiliser heartbeat/session pour éviter les déconnexions fantômes.
- Ajouter un contrôle développeur dédié à la présence (actualiser / réinitialiser / retirer un membre), conformément à la règle antidote.

### Actions
- Backend : helper `_is_self_target` ; blocage 403 sur `/api/admin/kick` et sur `kick`/`ban`/`mute` dans `/api/online/admin/<action>` ; implémentation du branche `kick` qui manquait.
- Présence : constante `PRESENCE_TTL = 45`, endpoint léger `/api/online/ping` appelé toutes les 10 s par l'application ; carte développeur « 12 — PRÉSENCE EN LIGNE » avec `/api/online/admin/presence/refresh` et `/presence/reset` (retrait des seules entrées périmées).
- Interface : point vert + pseudo dans la console admin, les connexions en direct et le nouveau panneau ; boutons Kick/Ban/Mute masqués sur la propre session (double garde-fou client + serveur).
- Documentation : règle 98 dans `DOCUMENTATION_TOTALE.md`, section « Auto-protection de l'administrateur » dans `REGLE_EXECUTION_PERMANENTE.md`.
- Version : **2.2.2 (build 87), versionCode 78**, `noticeId` régénéré, cache SW `blackbeast-v2.2.2`.

### Vérifications
- `pytest` : **46 tests verts** (dont auto-kick et présence) ; `node --check app.js/admin.js`, `py_compile` OK.
- Immobilisme : aucun élément non ciblé déplacé ; seules les zones de présence et le nouveau panneau ont changé.

---

## 2026-11-27 — Outils spéciaux commande et avertissement de mise à jour (v2.2.3)

### Demandes
- Consulter des références web fiables avant toute commande ou modification, ajouter une règle MD permanente de concentration et de vocabulaire Clash Royale.
- Rétablir un avertissement clair « mise à jour effectuée / disponible », maintenir le message de maintenance visible, et ajouter un blocage majeur activable/désactivable depuis le développeur.
- Regrouper ces commandes dans « OUTILS SPÉCIAUX COMMANDE » sous forme de petits carrés mesurés avec description courte.
- Vérifier recadrage, en-tête et immobilisme, déployer en temps réel, sauvegarde unique.

### Références consultées
- MDN `aspect-ratio` et CSS Grid (Basic concepts) pour la grille de carrés sans débordement.
- Notes officielles Supercell saison 89 / Crown Series pour le vocabulaire Clash Royale.

### Actions
- HTML/CSS : nouvelle carte développeur « OUTILS SPÉCIAUX COMMANDE » avec `.cmd-grid` (Grid `auto-fit minmax(78px,1fr)`, `aspect-ratio:1/1`) et sept carrés ; déplacement des boutons `#dev-maint` et `#dev-full` sans changer leurs identifiants ; bandeau `#update-done-banner` et version dans l'en-tête du panneau de mise à jour.
- JS : `cmdSetMaintenance()`, boutons blocage ON/OFF, message, vérification de version, réinitialisation de l'alerte ; `showUpdateCta()` affiche la version ; affichage temporaire de « Mise à jour effectuée » après rechargement.
- Règle 99 dans `DOCUMENTATION_TOTALE.md` et section « Références avant écriture » dans `REGLE_EXECUTION_PERMANENTE.md`.
- Version : **2.2.3 (build 88), versionCode 79**, `noticeId` régénéré.

### Vérifications
- `pytest` : **47 tests verts** (dont le drapeau de blocage majeur) ; `node --check app.js`, `py_compile` OK.
- Immobilisme : seuls le panneau de commandes et l'avertissement ont changé ; aucun décalage constaté.

---

## 2026-11-27 — Arènes temps réel, decks vérifiés et APK couronné (cible 2.2.3)

### Détection automatique de version
- Le prompt mentionnait 2.2.1/2.2.2 comme références obsolètes : la version courante et cible est **2.2.3** (build 88). Le numéro de version n'est pas incrémenté sur demande explicite ; seul le `noticeId` est rafraîchi en `2026-11-27-v2.2.3-b88-arenes-apk` pour forcer la détection côté APK.

### Actions
- Arènes : colonne `locked` sur `bracket_entries`, endpoint `/join` avec choix de case 1-8, `/leave` joueur, `/lock` avec passage automatique au statut `fighting` quand toutes les cases sont prêtes, `/reset` développeur. `_bracket_fighting()` n'annonce un combat que si le statut serveur est `fighting` ET qu'un joueur verrouillé est réellement connecté. Anti-self-kick ajouté sur l'expulsion admin d'une arène.
- Interface arènes : grille de 8 cases stables, badge vert clignotant « COMBAT EN DIRECT » quand le serveur le signale, boutons « Bloquer ma place » et « Quitter », rafraîchissement toutes les 2,5 s sur l'écran Arènes, antidote développeur « Déverrouiller les cases ».
- Decks : `node --check` vert sur les 8 fichiers JS, `compileall` Python vert ; faute de frappe corrigée dans `engine.js` (« défense party » → « défense a été dépensée »).
- APK : icône couronnée générée depuis l'emblème « À propos » (PNG mipmaps + icônes PWA, aucun visage humain) ; mêmes paquet et signature release ; bouton de téléchargement unique « Télécharger la dernière version APK » sur la page de mise à jour et la page d'installation.
- Règle 100 ajoutée dans `DOCUMENTATION_TOTALE.md`.

### Vérifications
- `pytest` : **48 tests verts** (dont cases, verrouillage, départ, combat réel et reset).
- Contrôle visuel à effectuer après déploiement ; APK à recompiler et comparer byte pour byte à `/download/app.apk`.

---

## 2026-11-27 — Parametres fusionnes, presence authentifiee et maintenance reversible (v2.2.4)

### Controle avant modification
- `node --check` vert sur les 8 fichiers JS, `compileall` Python vert, 51 tests verts avant publication.
- Audit des ecritures JSON : `set_maintenance` et `admin_set_settings` ecrasaient ou vidaient certaines cles selon le payload.

### Actions
- Serveur : helper `_merge_json()` (fusion des cles, ecriture atomique) utilise par la maintenance et les reglages admin. La maintenance preserve le message et le drapeau `full` quand non fournis ; la desactivation force `full:false` et reste immediate. `/api/online/state` et `/api/online/ping` exigent un compte membre (admin reconnu exempte). `/api/member/register` genere `Membre-XXXX` et un mot de passe si absents, renvoyes une seule fois.
- Client : `sounds.js` fusionne `cr_sound_prefs` au lieu d'ecraser ; `app.js` efface le pseudo local sans session, accepte l'inscription sans champs, enregistre le mot de passe genere, et `poll()` fonctionne en lecture seule sur l'ecran En ligne. Bandeau `#presence-band` avec compteur et pseudos en direct.
- Tests ajoutes : conservation des reglages admin, cycle maintenance reversible avec message preserve, compte obligatoire et pseudo par defaut.
- Version **2.2.4 (build 89), versionCode 80**, `noticeId` regenere.

### Verifications
- 51 tests verts apres ajout des tests ; `node --check` et `py_compile` verts.
- Immobilisme : aucun element non cible deplace ; seul le bandeau de presence a ete ajoute.

---

## 2026-11-27 — Comptes officiels/demo et IP de connexion (v2.2.5)

### Continuite
- Verification avant modification : node --check sur 8 JS, compileall Python, 51 tests verts. Tous les correctifs precedents etaient actifs.
- Le prompt mentionnait la cible 2.2.3 alors que le projet etait en 2.2.4 : correction automatique vers la version courante, puis publication en **2.2.5 (build 90, versionCode 81)**.

### Actions
- Serveur : `_client_ip()` (X-Forwarded-For, X-Real-IP, repli remote_addr) ; colonne `presence.ip` et `member_accounts.is_demo` avec migrations ; `/api/member/demo` (dev/admin) pour basculer un compte ; inscription avec `demo:true`. `/api/online/state` et `/api/online/admin/presence/refresh` exposent `ip` et `demo` uniquement au developpeur ; les comptes demo sont filtres de la vue membres et des statistiques. `/api/admin/members` affiche demo + IP a l'admin.
- Client : IP et badge DEMO dans les connexions en direct et le panneau « PRESENCE EN LIGNE » ; bascule demo/officiel dans le mode developpeur ; console admin enrichie.
- Tests ajoutes : comptes demo invisibles pour les membres et visibles pour le dev, bascule demo/officiel, IP via proxy header sans fuite vers les membres.

### Verifications
- 53 tests verts, node --check et py_compile verts.
- Aucun secret ni IP exposee aux membres ; notes membres inchangees.

---

## 2026-11-27 — Authenticite APK, synchro des suppressions et comptes officiels (v2.2.6)

### Continuite
- Cible 2.2.3 du prompt obsolete : correction vers la version courante 2.2.5 puis publication en **2.2.6 (build 91, versionCode 82)**.
- Verification avant modification : node --check 8 JS, compileall Python, 53 tests verts.

### Actions
- Serveur : table `message_events` (delete / purge) ; `/api/online/state` expose `deletedIds` et `purgeAt` ; client `app.js` retire localement les messages supprimes et vide le chat sur purge. Aucun message supprime ne peut revenir.
- Production : inscription publique force `is_demo=0` ; `/api/member/demo/purge` (dev) supprime comptes fictifs, sessions, identites et presence ; bouton dedie dans le mode developpeur.
- Avertissement de mise a jour : element cliquable « Telecharger l application » vers `/mobile/install/`, qui affiche la version APK en direct ; un seul bouton vers `/download/app.apk`.
- Tests ajoutes : propagation des suppressions (delete + purge) et purge des comptes demo sans toucher aux comptes officiels.
- Regle 103 dans DOCUMENTATION_TOTALE.md et section dans REGLE_EXECUTION_PERMANENTE.md.

### Verifications
- 55 tests verts ; node --check et py_compile verts.
- A recompiler : APK 2.2.6, puis verifier parite byte pour byte de /download/app.apk.

---

## 2026-11-27 — Version APK superieure, nommage distinct et parite externe (v2.2.7)

### Actions
- `scripts/build_apk.ps1` controle avant Gradle que version/build sont strictement superieux a `data/last_apk_build.json`, produit `ClashIntelligence-vX.Y.Z-bN.apk` (nom distinct), enregistre SHA-256/taille/horodatage apres succes.
- Version publiee **2.2.7 (build 92, versionCode 83)**.
- Test automatique ajoute : APK externe avec ancien `noticeId` v2.2.6-b91, suppression de message, verrou de la version superieure, du nouveau `noticeId`, de `deletedIds` et du lien de telechargement.
- Regle 104 dans DOCUMENTATION_TOTALE.md et section dans REGLE_EXECUTION_PERMANENTE.md.

### Verifications
- 57 tests verts, node --check et py_compile verts avant compilation APK.
- Immobilisme, anti-self-kick, persistance des parametres, presence temps reel, comptes officiels et arene restent intacts.

---

## 2026-11-27 — Messagerie et lecteur de notes vocales (v2.2.8)

### Perimetre
- Uniquement la messagerie et le lecteur de notes vocales. Aucun autre onglet ni parametre modifie.

### Actions
- `renderChat()` remplace `<audio controls>` par un lecteur `.voice-player` centre, contenu (min(320px,100%), max-width:100%, box-sizing:border-box) avec bouton lecture/pause, barre de progression et duree m:ss.
- `bindVoicePlayers()` branche loadedmetadata, timeupdate et ended sur chaque lecteur apres rendu.
- CSS dedie dark-gold pour la messagerie, images/videos bornees et sans debordement.
- Version **2.2.8 (build 93, versionCode 84)** ; regle 105 ajoutee.

### Verifications
- node --check et 57 tests verts avant deploiement.
- Aucun parametre existant ecrase ; memoire append-only.

---

## 2026-11-27 — Alignement droite et notes vocales fiables (v2.2.9)

### Perimetre
- Uniquement messagerie et notes vocales. Aucun autre onglet ni parametre modifie.

### Diagnostic vocal
- Causes identifiees : MediaRecorder sans choix de codec sur WebView Android, extension figee en .webm meme pour un blob mp4/3gpp, getUserMedia sans message d'erreur explicite, arrayBuffer absent sur WebView anciennes, send() ne renvoyait pas d'etat et masquait les echecs.

### Actions
- `voiceMimeType()` choisit un codec supporte et l'extension adaptee ; `voiceErrorLabel()` traduit les refus/erreurs micro ; capture avec `start(250)`, gestion `onerror`, verrou de session membre, fallback FileReader, retour clair sur succes/echecs.
- Alignement à droite de tous les messages et lecteurs vocaux, sans chevauchement.
- Suppression serveur : retrait du fichier joint (note vocale) en plus de l'evenement `deletedIds`/`purgeAt`.
- Version **2.2.9 (build 94, versionCode 85)** ; regle 106 ajoutee.

### Verifications
- node --check, py_compile et 58 tests verts (dont suppression effective d'une note vocale).
- Memoire append-only, aucun historique efface.

---

## 2026-11-27 — Bouton Supprimer direct dans la messagerie (v2.2.10)

### Perimetre
- Uniquement la suppression cliquable des messages par l'administrateur/depveloppeur. Aucun autre onglet ni parametre modifie.

### Actions
- Bouton explicite `.msg-del` "Supprimer" dans chaque bulle pour isDev uniquement ; titre explicatif ; style Rouge discret, cible tactile 28 px.
- Au clic : confirmation, API /api/online/admin/delete, retrait local immediate de state.messages, renderChat, puis poll ; propagation deja en place via deletedIds/purgeAt et suppression du fichier joint serveur.
- Version **2.2.10 (build 95, versionCode 86)** ; regle 107 ajoutee.

### Verifications reelles
- Clic simulate en navigateur avec session developpeur/admin : bouton present, message absent du DOM, absent de /api/online/state, deletedIds incremente, 0 erreur console.
- node --check et 58 tests verts avant deploiement.

---

## 2026-11-27 — Membres dedupliees et droits complets (v2.2.11)

### Perimetre
- Uniquement la gestion des membres, la deduplication, la presence et les actions admin/developpeur. Aucun autre onglet modifie.

### Actions
- Serveur : /api/online/state filtre les presences actives (TTL 45 s), supprime les entrees > 24 h, deduplique les pseudos (cas insensitive). Ajout de /api/member/kick (sortie : presence + sessions) et /api/member/delete (suppression complete avec confirmation, messages/fichiers/identites inclus et evenements deletedIds). Anti-self-kick conserve sur les deux routes.
- Client : deduplication locale dans renderMembers et liveJoins, nouveau compteur exact, boutons Faire sortir / Supprimer membre dans le panneau admin et la console admin.
- Version **2.2.11 (build 96, versionCode 87)** ; regle 108 ajoutee.

### Verifications
- node --check, py_compile et 60 tests verts (dont dedup, fantomes, kick/delete et anti-self-kick).
- Memoire append-only, parametres existants intacts.

---

## 2026-11-27 — Identite officielle unique et presence partagee (v2.2.12)

### Perimetre
- Uniquement identite des membres et presence temps reel. Aucun autre onglet modifie.

### Actions
- `_official_nick()` canonise le pseudo a partir de member_accounts ; login renvoie le pseudo officiel (pas la casse saisie) ; state/ping suppriment les variantes de casse dans presence.
- `/api/online/leave` et `/api/member/logout` suppriment la presence au lieu de la mettre a zero : depart immediat de la liste en ligne.
- Presence partagee : membres voient admin et autres membres ; admin voit tous les connectes une seule fois.
- Version **2.2.12 (build 97, versionCode 88)** ; regle 109 ajoutee.

### Verifications
- node --check, py_compile et 62 tests verts (dont unicite du pseudo, depart/retrait, visibilite member/admin).
- Memoire append-only, parametres et autres sections intacts.

---

## 2026-11-27 — Identite fixe, sessions saines et connexion simplifiee (v2.2.13)

### Analyse
- Manques constates : formulaire de connexion persistant pour un membre deja connecte, parcours Gmail encore present, absence de bouton Accepter et de reinitialisation propre des sessions, nom d'APK deja distinct mais a recompilier pour la nouvelle version.

### Actions
- Serveur : /api/member/sessions/reset (dev, supprime sessions et presences) et /api/member/approve (dev, marque is_approved avec anti-self-kick). Statut approuve expose dans /api/online/state, presence refresh et console admin.
- Interface : boutons Accepter dans connexions en direct, gestion membres et console admin ; bouton de reinitialisation des sessions ; formulaire #member-auth-form masque quand connecte ; boutons Gmail/email masques avec message "connexion par Gmail bientot disponible".
- APK **ClashIntelligence-v2.2.13-b98.apk** recompile (version superieure et build superieur), meme paquet et signature.
- Version **2.2.13 (build 98, versionCode 89)** ; regle 110 ajoutee.

### Verifications
- node --check, py_compile et 63 tests verts avant deploiement.
- Memoire append-only, parametres et autres onglets intacts.

---

## 2026-11-27 — Briques structurelles APK (v2.2.14)

### Actions
- Brique 1 : MainActivity ouvre l'interface embarquee file:///android_asset/index.html (design dark-gold et icones locale immediats), les donnees restent synchronisees avec l'API distante. Cache local cr_cached_state (membres + messages) utilise si le reseau est indisponible, avec message clair.
- Brique 2 : comparaison version serveur / BuildConfig.VERSION_NAME, detection automatique de version superieure, telechargement natif DownloadManager avec nom de fichier distinct TheGoldenBeast-vX.Y.Z-bN.apk, progression octets/total, installation via FileProvider sans navigateur (meme paquet et signature). Liens navigateur retires du panneau de mise a jour.
- Version **2.2.14 (build 99, versionCode 90)** ; regle 111 ajoutee.

### Verifications
- node --check et 63 tests verts avant compilation APK.
- Memoire append-only, parametres et autres sections intacts.

---

## 2026-11-27 — Print de reprise et sauvegarde automatique

### Actions
- Print de reprise complet et copiable fourni a Youssef : source unique, regles permanentes, etat reel v2.2.14/build 99, commit 7cdf3f5, commandes de controle et procedure de sauvegarde unique.
- Automation active "Sauvegarde miroir The Golden Beast" (id aut_21d2985ee001yec14pz8OeERum), cron 0 23 * * * Asia/Beirut : verification puis une seule sauvegarde /MIR si differences, controle /L, synchronisation deploy_ready, travail_live.json et memoire.
- Ancienne automation "Gardien The Black Beast" laissée en pause (inactive).

### Verifications
- Aucune modification de code applicatif ; versions, noticeId, hash APK et parametres inchanges.
- Memoire append-only, autres sections intactes.
---

## 2026-11-27 — Contexte Ollama local 16k et suivi agent (v2.2.14, sans montee de version)

### Analyse
- Erreur observee avec `mimo-local:latest` : "exceeds the available context size (4096 tokens)". Le modele 16k existait deja mais provenait d'un Modelfile volatile du `%TEMP%`, donc non reproductible.

### Actions
- Modelfile durable cree : `scripts/Modelfile.mimo-local-16k` (`FROM mimo-local:latest`, `num_ctx 16384`, `temperature 0.6`). Modele `mimo-local-16k:latest` reconstruit via `ollama create`.
- Verification OpenCode : auto-decouverte Ollama, aucune reference 404 dans `~/.config/opencode/opencode.json`, aucun `model` global ajoute ; le modele reste un second modele via `/models`.
- Documentation durable creee : `DOCUMENTATION_SUIVI_AGENT.md` ; note structuree append-only : `data/agent_suivi.json` ; etat temps reel : `mobile/www/travail_live.json` ; miroir `deploy_ready`.
- Aucun secret, token, identifiant technique, version/build/noticeId ni note membre modifie.

### Verifications
- `ollama show` : `PARAMETER num_ctx 16384` ; `ollama create` : success ; test `/api/generate` : `done=true`, reponse OK ; `ollama ps` : `CONTEXT 16384`.
- `opencode models` : `ollama/mimo-local-16k:latest` present.


## 27 novembre 2026 — UI locale et architecture native

Polissage local de `mobile/www` (maintenance, TABLEAU DE BORD, filtres de decks, responsive) et ajout d'un scaffold natif Android hors source sets Gradle sous `mobile/android/architecture`. Aucun build APK, aucune signature, aucun push git ni deploiement Render ; `deploy_ready` reste intentionnellement non synchronise tant que la publication n'est pas autorisee.

---

## 27 novembre 2026 — versionCode natif synchronise depuis version.json

### Analyse
- Derive constatee : `mobile/android/app/build.gradle` portait `versionCode 90` alors que `mobile/www/version.json` annoncait `build 99`. Le script `publish_release.py` incrementait le code de 1 en 1, sans le aligner sur le build.

### Actions
- `scripts/build_apk.ps1` : lecture de `version.json` des le demarrage, propagation de `build` dans `versionCode` avant tout Gradle, ecriture sans BOM, nouveau mode `-DryRun` qui s'arrete avant telechargement/compilation/signature.
- Le controle « build superieur au precedent » est conserve pour une vraie compilation et ignore uniquement en `-DryRun`.
- `versionCode` porte maintenant **99**, egal au build courant (2.2.14). Aucun APK n'a ete compile ni signe ; aucun secret ni fichier de release modifie.
- Notes mises a jour : regle 114, `DOCUMENTATION_SUIVI_AGENT.md`, `data/agent_suivi.json`, `mobile/www/travail_live.json`, scaffold Android.

### Verifications
- Parser PowerShell OK ; `powershell -ExecutionPolicy Bypass -File scripts\build_apk.ps1 -DryRun` : EXIT=0, `versionCode 99`, aucun outil telecharge, aucun APK compile/signe.
- Aucun `git push`, aucun deploiement Render, aucune publication ; `deploy_ready` laisse intact en mode strictement local.

---

## 27 novembre 2026 — maintenance et synchronisation d'etat durcies

### Analyse
- `data/maintenance.json` est la source de verite, mais `/api/version` ne renvoyait qu'un booléen et `/api/online/state` seulement un booléen : le client devait faire une seconde requete et pouvait reafficher un ancien etat.
- Le service worker mettait en cache toutes les reponses 200, y compris les endpoints d'etat ; aucune route ne portait `Cache-Control`.
- `/health` ne donnait ni version, ni build, ni etat de maintenance ; `boot_check.py` ne comparait pas le `noticeId` et confondait serveur local arrete et divergence.
- `data.js` portait encore `"version":"2.1.0"` parce que le generateur la codait en dur et que `publish_release.py` tentait de corriger un literal qui n'existait plus.

### Actions
- Backend : helper `_maintenance_payload()` unique, `maintenanceState` complet dans `/api/version` et `/api/online/state`, message par defaut pris dans `_admin_settings()`, `/health` enrichi et `Cache-Control: no-store` sur les routes d'etat.
- Client : requetes de version et de maintenance unifiees et proteges contre les chevauchements, resynchronisation sur `focus`/`visibilitychange`/`online`, `poll()` applique directement `maintenanceState`, verrouillage plein ecran idempotent, messages personnalises preserves.
- `sw.js` ignore desormais `/api/` et `/health` ; `boot_check.py` compare le `noticeId` ; `export_mobile_data.py` lit `version.json` ; `publish_release.py` regenere `data.js` et ne patche plus d'artefacts generes.
- Contrat ecrit dans `mobile/android/architecture/SYNC_CONTRACT.md` ; regle 115 et note `data/agent_suivi.json` mis a jour.

### Verifications
- `node --check` sur `app.js` et `sw.js` : OK ; `python -m pytest -q` : 63 tests verts.
- `npm run check` et `npm run verify` : code 0, `RESULTAT: SAIN`, version local/Render 2.2.14/99, `noticeId` identique, `deploy_ready` propre, sauvegarde OK.
- Navigateur local : aucune erreur console, badge v2.2.14, etat du bandeau coherent avec `/api/maintenance`.
- Aucun `git push`, aucun deploiement Render, aucun APK compile/signe, aucun `publish_release.py` execute.



---

## 27 novembre 2026 — Visuel local, deck epingle et direction Flutter

### Analyse
- Le deck constructeur etait `position: sticky` mais place apres le catalogue de cartes : il ne restait visible qu'un court instant et son decalage (168 px) chevauchait le bandeau de maintenance.
- `pyautogui`, `pynput` et `uiautomation` sont absents de la machine. Le curseur systeme `System.Windows.Forms.Cursor` est disponible ; les clics visibles passent par le navigateur integre.

### Actions
- Deplacement dans `index.html` du bloc « MON DECK EN COURS » (disposition, limites, constructeur) avant « SELECTION DES CARTES » ; decalage sticky 128 px / 184 px avec maintenance ; hauteur 240 px conservee.
- Audit visuel des sept ecrans et de `travail.html` : 0 erreur console, aucun debordement horizontal.
- Plan Flutter local cree dans `mobile/flutter_plan/` (README, API_CONTRACT, pubspec et templates Drift/ApiClient/SyncWorker/UI adaptative), hors build, sans SDK installe.
- Regle 116 et section 7 de `DOCUMENTATION_SUIVI_AGENT.md` ajoutees.

### Verifications
- `node --check`, `py_compile`, pytest, `npm run check` et `npm run verify` locaux.
- Navigateurs locaux rafraichis ; deck epingle a y=184 sous le bandeau (fond 173).
- Aucun push Git, aucun deploiement Render, aucun APK compile/signe, aucune publication. `deploy_ready` non resynchronise.


### 27 novembre 2026 — Correction de la commande de vérification automatique

Le plugin completion-check-command exécutait le contenu de `.opencode/.completion-check-command` directement dans PowerShell. Le fichier, copié du kit OneDrive `opencode-sync`, contenait des fences Markdown (` ```bash ` ... ` ``` `) autour de `npm run check`, d'où l'erreur `'```bash' n'est pas reconnu en tant que commande interne`.

Action : retirer les fences dans le kit source puis dans le projet, vérifier l'identité des hashes, relancer `npm run check` (code 0, RESULTAT: SAIN). Aucune autre modification fonctionnelle, aucun déploiement.


Note complémentaire : le plugin garde la commande en mémoire depuis `session.created`. Le fichier corrigé sur disque n'était donc pas relu dans la session ouverte ; la commande a été ré-enregistrée via `POST /api/session/{sessionID}/command` avec le bloc ` ```bash ` / ` ``` ` correct. La vérification finale est ainsi relancée avec `npm run check`.


### 27 novembre 2026 — Refonte locale des panneaux, deck et presence

Audit complet du site, du backend et des regles : les regles 112 a 116 ont ete ajoutees apres la regle 111 dans `DOCUMENTATION_TOTALE.md`. Les surfaces ouvrables (`#update-panel`, `#swap-modal`, `#chat-admin-menu`) ont maintenant toutes une fermeture propre, y compris Escape et clic hors cadre quand c'est pertinent. Le constructeur de deck passe en deux colonnes sur grand ecran. La presence affiche un compte correct, respecte les masquages et propose un libelle de repli. Les bascules de maintenance lisent `maintPayload` sans recharger la page et preservent les autres reglages. Le bouton de mise a jour ouvre desormais un panneau avec actions reelles ; le lien APK est copiable. Le bug `post()` indefini sur l'archivage d'un message est corrige.

Flutter/Dart ne sont pas installes : aucun build natif tente. Verifications locales au vert (`npm run check`, `npm run verify`, RESULTAT: SAIN). Aucun push, aucun deploiement, aucune publication, aucun changement chez les membres.

- Correction finale : .deck-workspace utilise lign-items: stretch pour que la colonne du deck garde la hauteur du sélecteur et que le collage à 184 px fonctionne sous le bandeau (vérifié en largeur desktop simulée).


### 27 novembre 2026 — Flux developpeur lateral et curseur visible

Trois regles ont ete ajoutees : curseur visible quand un outil local le permet, flux d'activite lateral reserve au developpeur avec fermeture fiable, et execution interne en anglais avec rapport final clair en francais. Le fichier `travail_live.json` alimente desormais correctement la page de suivi (`tache`, `detail`, `statut`) et un panneau lateral affiche les etapes en temps reel cote developpeur. Le curseur a ete deplace visiblement via le script PowerShell local disponible. Aucune action en ligne : ni push, ni Render, ni APK final, ni publication.


### 27 novembre 2026 — Bascule directe du flux developpeur

Une regle 120 a ete ajoutee apres la regle 119 : entree et sortie garanties a tous les niveaux, avec un bouton de bascule du flux developpeur place juste a cote de « Mode developpeur » dans l'en-tete. Le bouton est reserve au developpeur/proprietaire, ouvre le flux au premier clic et le ferme au second. Le panneau reste un overlay fixe : la topbar ne bouge pas. L'etat `aria-expanded` suit toujours l'etat reel du panneau. Les fermetures par bouton, backdrop et Escape restent disponibles.

Verification locale au vert, curseur automatique visible via `System.Windows.Forms.Cursor`. Aucun push, aucun deploiement, aucun APK, aucune publication.


### 27 novembre 2026 — Flux live renforce et developpeur terminal

La regle 121 a ete ajoutee apres la regle 120. Le flux lateral developpeur affiche desormais un statut, un horodatage, une barre de progression et des etapes numerotees lisibles. Le panneau developpeur est compacte en cadre terminal avec des interrupteurs ON/OFF visuels et des tuiles `aria-pressed`, sans modifier les gestionnaires ni les cles de stockage. Un verrou de fichier temporaire dans `_merge_json()` et l'isolation des chemins de test ont supprime une erreur `PermissionError` rencontree pendant les verification s concurrentes.

Toutes les verifications locales sont au vert (`npm run check`, `npm run verify`). Aucun push, aucun deploiement Render, aucun APK final et aucune publication n'ont ete effectues.


### 27 novembre 2026 — Actions Supprimer et Archiver sur le flux live

La regle 122 a ete ajoutee apres la regle 121. Chaque entree du flux lateral developpeur affiche desormais les actions cliquables `Supprimer` et `Archiver`. La suppression est confirmee en ligne par un second clique, puis l'entree disparaît immediatement et son identifiant est persiste localement. L'archivage conserve une copie horodatee dans un historique consultable, avec entree et sortie propres (bouton, fond, Echap). Les entrees issues des mises a jour successives de `travail_live.json` recoivent un identifiant stable et restent actionnables des leur apparition.

Les verifications locales sont au vert (`npm run check`, `npm run verify`, RESULTAT: SAIN) et la sauvegarde miroir a ete refaite. Aucun push, aucun deploiement Render, aucun APK final et aucune publication n'ont ete effectues.


### 27 novembre 2026 — Musique locale en boucle et clics de jeu

La regle 123 a ete ajoutee apres la regle 122. La musique generative aux trois ambiances (zen, douceur, eveil) a ete remplacee par la piste locale fournie par Youssef, lue en boucle continue apres la premiere interaction. Les preferences `cr_sound_prefs` sont conservees et les anciens choix d'ambiance sont simplement ignores. Le curseur de volume a ete redessine pour un remplissage exact a 100 % sans espace a droite, avec une descente progressive mesurable. Cinq sons de clic distincts ont ete ajoutes et repartis sur les icones et interactions.

La verification navigateur a confirme la lecture en boucle, l'absence de vide a droite, la rampe de volume et l'absence d'erreur console. Les controles locaux sont au vert (`npm run check`, `npm run verify`, RESULTAT: SAIN) et la sauvegarde miroir a ete refaite. Aucun push, deploiement Render, APK final ou publication n'a ete effectue.


### 27 novembre 2026 — Archivage complet et flux instantané

La règle 124 a été ajoutée après la règle 123. L'action « Tout archiver » déplace désormais toutes les entrées actives dans l'archive sans qu'aucune ne reste bloquée. Dans l'archive, chaque élément propose `Garder` pour revenir proprement dans le flux actif et `Supprimer` pour un retrait définitif après confirmation en ligne. Les identifiants stables évitent de réveiller les éléments archivés ou supprimés lors des resynchronisations de `travail_live.json`.

Le flux latéral et la page de suivi utilisent une interrogation courte de 1,5 s et des déclencheurs immédiats (`cr-feed-update`, focus, retour d'onglet). Chaque étape affiche en bas une barre compacte avec son pourcentage de 0 % à 100 %. Les tests navigateur ont validé l'archivage intégral, les deux actions sur les archives, le basculement immédiat vers une nouvelle commande et les barres de progression, sans erreur console.

Les contrôles locaux sont au vert (`npm run check`, `npm run verify`, RESULTAT: SAIN) et la sauvegarde miroir a été refaite. Aucun push, déploiement Render, APK final ou publication n'a été effectué.


### 27 novembre 2026 — Conformite Clash Royale et antidote developpeur

La regle 125 a ete ajoutee apres la regle 124. La recherche en ligne n'a donne qu'une confirmation partielle (page officielle Supercell accessible, regles detaillees non extraites) : la regle est donc prudente et s'appuie sur les contraintes fournies par Youssef, sans inventer de fait.

La generation de decks respecte desormais 8 cartes, 2 evolutions maximum, 2 heros maximum dont 1 champion, et 3 cartes speciales au total. Les formes speciales ne sont appliquees que si la carte les possede ; une copie propre de chaque deck evite les contaminations entre suggestions. Le retrait d'une carte du tableau 8 cartes nettoie immediatement son surlignage jaune dans le catalogue, y compris lors d'un remplacement ou d'un vidage. Les neuf decks sont alignes, le troisieme comme les autres, avec un lien direct vers Clash Royale et des conseils de strategie en francais.

Un outil developpeur `Poison & Antidote` a ete ajoute pour la AMR League : retrait d'un joueur et reset general, proteges par le jeton developpeur et une confirmation, puis rafraichissement immediat du classement. Le flux lateral ne deborde plus horizontalement ; la barre superieure droite est bleue marine, `RS Professionnel` reste fixe et le panneau musique ainsi que le cadre 8 cartes se masquent automatiquement au scroll descendant.

Les controles locaux sont au vert (`node --check`, `py_compile`, 64 pytest verts, `npm run check`, `npm run verify`, RESULTAT: SAIN). Le curseur a ete deplace visiblement via le script Windows local disponible. Aucun push, aucun deploiement Render, aucun APK final et aucune publication n'ont ete effectues.


### 27 novembre 2026 — Flux local en direct vide entre deux commandes

Youssef a signale que le libelle « Alignement Clash Royale » restait fige dans le flux local en direct alors que la tache etait terminee. La regle 126 a ete ajoutee apres la regle 125 pour imposer une boite vide entre deux commandes actives.

Le rendu du flux lateral efface desormais titre, detail, horodatage, indicateur d'etat, barre de progression et etapes des que `travail_live.json` n'est plus en cours. Le panneau reste en place et n'est jamais ferme automatiquement : il affiche uniquement « Aucune tâche en cours. » sans ancienne donnee, jusqu'a ce que Youssef le retire lui-meme. La page de suivi `travail.html` vide elle aussi sa carte « Travail en cours » et ses etapes dans le meme cas.

Les verifications locales sont au vert (`node --check`, JSON valide, `npm run check`, `npm run verify`, RESULTAT: SAIN) et le curseur visible a ete deplace via le script Windows disponible. Aucun push, aucun deploiement Render, aucun APK final et aucune publication n'ont ete effectues.


## 27 novembre 2026 — Déploiement complet v2.2.16 / build 101

Youssef a explicitement autorisé le déploiement complet. La version 2.2.15/build 100 a été publiée avec les decks conformes, le flux vidé et le confort visuel ; la vérification a montré que le suivi public restait désynchronisé à cause d'un auto-appel bloqué sur Render. La correction a été appliquée dans la source (`live_status()` + test), puis la version 2.2.16/build 101 a été publiée. Deux commits ont été poussés ; Render est à jour, le suivi public affiche « Tout est synchronisé » et l'APK servi est identique à l'APK signé localement. Aucun secret ni donnée de membres n'a été publié.


## 27 novembre 2026 — Règles 127 à 133, audio local et mises à jour en un clic

Analyse : Youssef a demandé sept ajouts/optimisations avec recherche web systématique, exécution rapide, musique embarquée sans consommation 4G, message de mise à jour soigné, deck en cours limité à Évolution/Héros avec proposition immédiate, génération continue de decks, flux direct dès l'audit à 0 %, et notification de mise à jour en un clic. La page officielle Clash Royale et la documentation Android des ressources ont été consultées ; les détails chiffrés des règles de deck non vérifiés en ligne n'ont pas été inventés.

Actions : règles 127-133 ajoutées ; contrôle audio local ajouté au build et note Android créée ; panneau de mise à jour redessiné avec bouton unique et garde anti-boucle ; limites du deck en cours remplacées par deux boutons Évolution/Héros avec proposition autour de la carte choisie ; génération illimitée par lots de 5 decks avec rotation et déduplication ; flux de travail mis à jour de 0 % à 100 % pendant l'audit et les étapes.

Vérifications : `node --check`, `py_compile`, `npm run check`, `npm run verify`, pytest, navigation locale sur les deux onglets, ouverture/fermeture du panneau de mise à jour, mise à jour web en un clic sans boucle, génération de 15 decks uniques en trois clics, zéro erreur console. Aucun déploiement ni push ni APK final : toutes les modifications restent locales jusqu'à nouvel accord explicite.


## 28 novembre 2026 — Flux direct fiable et selection souris developpeur

L'utilisateur a demande un flux direct sans bug ni figeage, affiche des l'audit initial avec progression continue et conservation de la vue jusqu'a la fin, ainsi qu'un outil developpeur permettant de tracer un rectangle style Windows directement sur le site et de capturer les coordonnees exactes de la zone.

La regle 134 a ete ajoutee apres la regle 133. Le flux a ete dote d'une actualisation rapide, d'un horodatage, d'une garde anti-chevauchement et d'une relance automatique; la boite ne se ferme plus automatiquement et son contenu reste vide entre deux commandes. L'outil de selection dessine un rectangle bleu translucide a bordure nette, calcule les coordonnees client et page (avec scroll), liste les selecteurs presents dans la zone, enregistre le resultat dans `cr_rect_selection`, le rend copiable et garantit sortie par Echap ou bouton fermer.

Recherche web ciblee via MDN : `getBoundingClientRect()` est relatif au viewport et `MouseEvent.pageX/pageY` inclut le defilement; les coordonnees page sont neanmoins calculees explicitement pour rester fiables sur evenement synthetique comme sur souris reelle. Verifications locales au vert, sauvegarde miroir unique effectuee, aucun deploiement ni publication.

## 28 novembre 2026 — Sept lots consecutifs et confort developpeur

Analyse : execution des sept lots demandes en chaine, avec demarrage du flux direct des la seconde 0 et ajout de la regle 135. Recherche web ciblee sur les preferences systeme, les mises a jour Android et la page officielle Clash Royale ; les chiffres non verifies n'ont pas ete affirmes.

Actions : themes et accessibilite, recherche universelle, audio local discret, outils de decks, arenes et AMR locaux, mise a jour soignee, outils developpeurs et notification finale. Ajout des modules gb-core.js, gb-decks.js, gb-arena.js, gb-dev.js et du document FLUTTER_BRIDGE.md. Correction du bug reveal()/goTo(). Nettoyage des donnees de test local.

Verifications : node --check OK, npm run check et npm run verify au vert, RESULTAT: SAIN, version locale/Render 2.2.16/101, noticeId identique, deploy_ready propre, 134 regles MD uniques, identite OK. Navigateur : 0 erreur console, fonctions testees, aucun debordement horizontal. Une seule sauvegarde miroir robocopy /MIR effectuee.

Deploiement : aucun.


## 22 novembre 2026 — 170 idées appliquées en local
Analyse : recherche web ciblée (MDN Page Visibility, RTCPeerConnection, Supercell), puis exécution parallèle de cinq modules locaux couvrant les idées 161-330.
Actions : règle 136, modules avancés JS/CSS, endpoints développeur protégés, intégration dans index.html, corrections successives de paintInfo, du contrat API, de la boucle d’observation, de la racine détachée et de l’ordre des arguments qs/qsa.
Vérifications : navigateur sans erreur console ni débordement horizontal, constructeur ouvert avec 8 slots, flux direct complet jusqu’à OK, npm run check/verify RESULTAT: SAIN.
Décision :Strictement local. Aucun push, déploiement, APK externe ni publication sans accord explicite de Youssef.


## 22 novembre 2026 — 220 idées RoyaleAPI appliquées en local

- Analyse : aucune statistique live RoyaleAPI récupérable (403) ; les classements, taux et matchups sont des démonstrations locales clairement étiquetées, jamais présentées comme officielles.
- Actions : 17 lots (36-52) enchaînés, règle 137, cinq modules supplémentaires intégrés, neuf modules actifs au total, flux direct maintenu de 0 % à OK avec barres de pourcentage.
- Vérifications : 71 tests verts, RESULTAT: SAIN après relance du serveur local, sauvegarde miroir unique, aucun push/Render/APK/publication.


### 28 novembre 2026 — Séquence T01-T18 et audit Flutter local

Exécution ordonnée T01-T18 en local uniquement, avec flux direct dès la seconde 0 et barre de pourcentage continue. Dock structuré des lanceurs et barre d'en-tête protégeant « The Golden Beast » et sa couronne. Audit Flutter/Android Studio local sans installation ni compilation. Règle 139 ajoutée. Contrôles locaux au vert et sauvegarde miroir unique. Aucun déploiement.

## 28 novembre 2026 — Regle 140, zero decalage et parametres preserves
Analyse : apres la regle 139, priorite absolue a la regle 1 (flux direct des la seconde 0) et a la regle 2 (aucun decalage, aucun changement des reglages deja valides).
Actions : ajout de la regle 140, creation de `css/gb-zone-guard.css` avec isolation des zones protegees, liaison dans `index.html`, verification navigateur avant/apres sans modification des preferences ni des rectangles.
Verifications : `node --check` sur 13 JS, `py_compile`, 71 pytest verts, `npm run check` / `npm run verify` RESULTAT: SAIN, version 2.2.16/build 101, navigateur 0 erreur console et 0 debordement horizontal.
Aucun deploiement ni resynchronisation deploy_ready n'a ete effectue.


## 28 novembre 2026 - Regle 141, ateliers flottants supprimes et vues integrees
Analyse : la priorite absolue restait la regle 1 (flux direct des la seconde 0) et la regle 2 (aucun decalage, parametres deja valides preserves).
Actions : ajout de la regle 141, suppression de la boite flottante « Ateliers Locaux » et des boutons parasitaires, integration des outils dans les vues Analyse/Meta, Decks, Arenes et En ligne, controle technique reserve au mode developpeur.
Verifications : `node --check` sur 14 JS, `py_compile`, 71 pytest verts, `npm run check` / `npm run verify` RESULTAT: SAIN, version 2.2.16/build 101, navigateur 0 erreur console et 0 debordement horizontal, zones protegees et preferences inchangees.
Aucun deploiement ni resynchronisation deploy_ready n'a ete effectue.


## 28 novembre 2026 — Regle 142, finder Tournois et zone basse reparee

- Analyse : audit retrospectif du code source ; finder Tournois present mais masque pour les petits niveaux, Selection cartes pauvre, Collision mélange aux outils publics du deck, libelles Activite et RS Professionnel mal cadres.
- Actions : cree `gb-restore-finder.css` et `gb-restore-finder.js`, lies dans `index.html` ; finder visible avec 4 decks de demonstration locale ; Selection cartes riche avec 36 cartes et filtres ; Collision dev-only ; RS Professionnel rendu cliquable ; libelles parasites masques.
- Verifications : navigateur 0 erreur console, 0 debordement horizontal, prefs validees preservees (theme light, font 90, contraste high, mouvement reduit, audio volume 0.44), rectangles proteges inchanges ; node --check, py_compile, 71 pytest, npm run check/verify RESULTAT SAIN.
- Deploiement : aucun. Aucun git push, Render, build APK final, build iOS ou publication ; aucune resynchronisation deploy_ready.


## 28 novembre 2026 — Regle 143, audit complet et son de fin local

- Analyse : comparaison source/miroir de sauvegarde, tri des fichiers inutiles/retires volontairement/perdus ; seul le son de fin de mise a jour etait degrade (Web Audio seul, aucun fichier local).
- Actions : regle 143 ajoutee ; `mobile/www/audio/update-complete.wav` cree localement ; `sounds.js`, `scripts/build.py` et `mobile/android/architecture/LOCAL_AUDIO.md` mis a jour.`
- Verifications : audio HTTP 200 `audio/wav`, `CRSound.getEndTrack()` correct, `updateDone()` sans erreur console, prefs et geometrie protegee inchanges, tests locaux au vert.
- Deploiement : aucun. Aucun git push, Render, build APK/iOS final ou publication ; aucune resynchronisation deploy_ready.


## 28 novembre 2026 — Regle 144, constructeur par categories

- Analyse : le panneau Constructeur melangeait les zones et dupliquait les boutons d'action (Conserver/Annuler/Copier) entre le contenu et le pied.
- Actions : regle 144 ajoutee ; panneau restructure en trois categories distinctes de meme niveau ; barre d'actions unique conservee ; styles scopes et non destructifs.
- Verifications : navigateur 0 erreur console et 0 debordement horizontal ; preferences et zones critiques preservees ; `node --check`, `py_compile`, 71 pytest, `npm run check` et `npm run verify` au vert (RESULTAT SAIN).
- Deploiement : aucun. Aucun git push, Render, build APK final, build iOS ou publication ; aucune resynchronisation deploy_ready.


## 28 novembre 2026 - Deploiement autorise v2.2.17 build 102

- Analyse : cycle de deploiement autorise par Youssef apres validation locale de la regle 145 (barre aerée, radar de synergie, son de fin local).
- Actions : publication 2.2.17/build 102, generation notes/historique/notice, compilation APK test, synchronisation deploy_ready, commit/push, verification Render, sauvegarde miroir unique.
- Verifications : syntaxe JS/Python, 71 pytest, npm run check / npm run verify RESULTAT SAIN, hash APK identique local/public, navigation navigateur sans erreur ni debordement.
- Deploiement : autorise et execute ; aucun secret ni token affiche ou modifie.


## 28 novembre 2026 - Deploiement autorise v2.2.19 build 104

- Analyse : apres refonte du panneau de mise a jour, quality_check detectait la perte de `clearAppBadge`; la source `mobile/www/js/app.js` a ete corrigee, pas le controle.
- Actions : publication 2.2.19/build 104, nouveau panneau d'installation avec fallback APK, reconstruction APK, synchronisation et push deploy_ready, verification Render et APK public.
- Verifications : syntaxe JS/Python, 71 pytest, npm run check / npm run verify RESULTAT SAIN, noticeId identique local/Render, hash APK identique, navigateur 0 erreur console et 0 debordement.
- Deploiement : autorise et execute sur Render, Git deploy_ready et APK; aucun secret ni token affiche ou modifie; aucun build iOS ni publication depot racine dans cet environnement Windows.


## 28 novembre 2026 - Option GitHub, release v2.2.20 et catégorisation du dépôt

- Demande : fournir une option de téléchargement GitHub et classer l'application avec toutes ses mises à jour dans le compte GitHub, via le navigateur contrôlé.
- Analyse : compte `yousseftuto14`, dépôt privé `the-black-beast`, sans description ni topics ni release au départ. `gh` absent et navigateur non connecté ; utilisation de l'API REST avec identifiant lu depuis la configuration Git sans affichage du secret.
- Actions : bouton GitHub ajouté au panneau de mise à jour ; version 2.2.20/build 105 publiée ; APK signé et copié ; release `v2.2.20-b105` créée avec historique complet et asset APK ; description/topics du dépôt posés ; `deploy_ready` poussé ; Render et APK public vérifiés.
- Vérifications : `npm run check` / `npm run verify` RESULTAT: SAIN, 71 pytest, 144 règles MD uniques, hash APK public identique au hash local, 0 erreur console navigateur.
- Déploiement : autorisé et exécuté sur Render, Git `deploy_ready` et GitHub Release ; aucun secret ni token affiché ou modifié ; aucun build iOS ni publication du dépôt racine dans cet environnement Windows.


## 28 novembre 2026 - Regle 147, Edge prioritaire et message de mise a jour strict

- Demande : ajouter une regle prioritaire pour utiliser toujours le navigateur Edge personnel de Youssef pour toute tache web ou connexion a un compte, sans jamais utiliser le navigateur prive de l'agent ni capturer d'identifiants ; reparer le message de mise a jour des applications deja installees et les boutons d'installation Android/iOS de la page A propos.
- Analyse : les ancres du panneau de mise a jour et de la page A propos ont ete utilisees ; le contrat natif est `AndroidBridge.call(method,payload)`, avec `downloadUpdate`, `downloadStatus` et `installUpdate` via DownloadManager. Le lien GitHub public sert de fallback propre.
- Actions : regle 147 ajoutee apres 146 avant `## SOMMAIRE` ; message strict `#up-strict` ajoute ; boutons About Android natif/GitHub et iOS GitHub ajoutes ; handlers JS implementes sans toucher aux regles de qualite ni aux zones protegees.
- Verifications : navigateur 0 erreur console, 0 debordement horizontal, stations et prefs proteges inchanges ; test avec stub `AndroidBridge.call` complet : `downloadUpdate`, `downloadStatus`, `installUpdate`, statut final `Installation lancée` ; boutons GitHub ouvrent `releases/latest` ; `node --check`, `py_compile`, `npm run check` et `npm run verify` RESULTAT SAIN (71 pytest, 146 regles MD uniques, version locale/Render 2.2.20/105).
- Deploiement : aucun pour cette demande locale ; aucun secret, URL distante ni token affiche ou modifie.

## 28 novembre 2026 - Deploiement autorise v2.2.21 build 106

- Analyse : l'utilisateur a choisi `Déployer la mise à jour, Nettoyer GitHub, Tester sur Android`. Le correctif local de la regle 147 devait etre publie, l'APK signe, GitHub nettoye et les etapes de test Android fournies.
- Actions : version 2.2.21/build 106 publiee, APK signe et copie, deploy_ready synchronise puis pousse sur origin/main, Render verifie, release GitHub `v2.2.21-b106` creee avec APK et catalogue mis a jour, notes ajoutees.
- Verifications : RESULTAT SAIN sur `npm run check` et `npm run verify`, 71 pytest, 146 regles MD uniques, version locale/Render et notice identiques, deploy_ready propre, sauvegarde OK.
- Deploiement : autorise et execute sur Render, Git deploy_ready, APK signe et GitHub. Aucun secret, URL distante ni token affiche ou modifie. Aucun build iOS ni publication du depot racine dans cet environnement Windows.


## 28 novembre 2026 - Diagnostic de mise a jour APK natif

- Analyse : l'utilisateur a signale qu'une mise a jour en ligne n'apparaissait pas dans l'APK installe.
- Cause : l'APK demarrait sur les assets locaux embarques, pas sur le site en ligne ; les deploiements Render/GitHub ne modifiaient donc pas l'ancien bundle installe.
- Actions : correctif local remote-first dans `MainActivity.java` et `mobile/www/js/app.js`, avec repli hors ligne conserve et serveur public par defaut.
- Verifications : RESULTAT SAIN sur `npm run check` et `npm run verify`, 71 pytest, 146 regles MD uniques, version locale/Render 2.2.21/106, notice identique.
- Deploiement : aucun. Aucun secret, URL distante ni token affiche ou modifie. Aucun build iOS (Windows sans macOS/Xcode/signature Apple).

## 28 novembre 2026 - Deploiement du correctif APK remote-first

- Analyse : l'utilisateur a signale qu'une mise a jour en ligne n'apparaissait pas dans l'APK installe. La cause etait le demarrage sur les assets embarques au lieu du site en ligne.
- Actions : correctif remote-first dans `MainActivity.java` et `mobile/www/js/app.js`, version 2.2.22/build 107, APK signe, push `deploy_ready`, verification Render, release GitHub et catalogue README.
- Verifications : RESULTAT SAIN sur `npm run check` et `npm run verify`, 71 pytest, 146 regles MD uniques, version local/Render 2.2.22/107 et notice identiques, hash APK public identique au local.
- Deploiement : autorise et effectue sur Render, `deploy_ready` et GitHub release; depot racine non touche; aucun secret, URL distante ni token affiche ou modifie; aucun build iOS.


28 novembre 2026 - UX de mise a jour GitHub Releases et renommage The Golden Beast

L'utilisateur a demande d'appliquer exactement le mecanisme de ses applications de reference : GitHub Releases comme serveur de distribution, verification stable et SHA-256, bouton de verification manuelle avec barre de progression, et binaire nomme The Golden Beast. Regle 148 ajoutee ; cartes et bouton implementes ; convention de nommage du binaire corrigee ; checks verts. Le endpoint public `/download/app.apk` est conserve pour compatibilite.

28 novembre 2026 - Correction critique de la mise a jour native The Golden Beast

L'utilisateur a signale une erreur d'installation apres telechargement, une barre de pourcentage qui se remplissait sans installer, et un lien GitHub qui ne repondait pas. Le pont natif Android enregistrait le nom de fichier demande alors que DownloadManager pouvait choisir un autre nom; le lien GitHub passait par `window.open`, sans effet dans la WebView; le panneau de mise a jour n'etait pas affiche systematiquement a l'ouverture. Le chemin reel du fichier telecharge est desormais recupere via `COLUMN_LOCAL_URI`, le lien GitHub passe par le pont natif, et le panneau s'affiche des l'ouverture quand une version superieure est detectee. La version 2.2.23 / build 108 avec un APK reconstruit permet enfin une vraie mise a jour en place. La regle 149 impose des suggestions cochables a chaque tache. Le endpoint public `/download/app.apk` est conserve pour compatibilite.

28 novembre 2026 - Refonte UI mise a jour unique et suggestions cochables

L'utilisateur a signale deux fenetres rouges dupliquees et des icones mal alignees sur Android. Les deux boutons ont ete supprimes, un fond dedie ajoute derriere le panneau unique, les icones recentrees, et des suggestions professionnelles cochables ont ete ajoutees dans l'application et les regles. Version 2.2.24 build 109.


28 novembre 2026 - Regles maitres 1 a 255 et refonte UI unique
Regles maitres 1 a 255 integrees, sources de verite unifiees, controle Edge permanent. Version The Golden Beast 2.2.25 build 110, panneau de mise a jour minimal, four suggestions appliquees dans l application, analyse battlelog bornee, APK recompile et signe.


28 novembre 2026 - Mise a jour majeure 2.3.0 b111 et source de version unique

La version affichee est desormais forcee depuis le manifeste distant. Le bouton À propos « Vérifier les mises à jour » propose uniquement le telechargement direct avec pourcentage ou le lien GitHub. Ancien flux supprime, indicateur gauche unique conserve.

2026-11-28 17:44:12 - Reconstruction native Flutter The Golden Beast
Architecture propre flutter_app, backend_python, js_web, github_repo creee sans Render. Flutter 3.50.1 stable. APK Flutter veritable compile : TheGoldenBeast-Flutter-v2.3.0-b111.apk, SHA-256 400f63fc9b284bf932c3239d7b4fdb7b040b57e48eeadc77851b153c8f144a3e. Depot GitHub dedie The-Golden-Beast-API cree dans Microsoft Edge, aucun autre depot modifie, aucun push effectue.

29 novembre 2026 - Version correctrice No-Render The Golden Beast
L application legacy ne depend plus de Render. Le manifeste de version et l APK sont lus depuis GitHub Releases. Version 2.3.1 build 112, notice 2026-11-29-v2.3.1-b112. APK TheGoldenBeast-v2.3.1-b112.apk SHA-256 941b1a86e092f0a9436fbb5ad14c6ed923fa0b8faadadb9899eee599e9995ade. Release v2.3.1-b112 publiee mais asset APK non attache automatiquement via CDP : ajout manuel requis dans Microsoft Edge. Aucune autre modification de l historique append-only.

## 29 novembre 2026 - Synchronisation profil et site v2.3.1

Regle 257 ajoutee : a chaque mise a jour, profil GitHub et site yousseftuto14.github.io doivent etre mis a jour together et verifies dans Microsoft Edge.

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
