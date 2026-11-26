# Cahier des charges — The Golden Beast

## Édition « Esprit Clash Royale, architecture saine »

**Version du document : 1.0 — 27 novembre 2026**
**Projet :** The Golden Beast (compagnon Clash Royale + communauté), version applicative courante 2.1.6 / build 84 (réconciliée le 27 novembre 2026 avec `version.json`, `build.gradle` et Render — ancienne annonce 2.1.12 / build 94 sans modification code effective).
**Destinataires :** Youssef (propriétaire), agent de développement, futurs contributeurs.

### Sources utilisées

1. Observation en direct du site officiel `clashroyale.com` / `supercell.com/en/games/clashroyale/` et de l'article **« Crown Series! » publié le 25 novembre 2026** ([lien](https://supercell.com/en/games/clashroyale/blog/news/crown-series/)).
2. `MASTERCLASS_THE_BLACK_BEAST.md` tel que repris dans `DOCUMENTATION_TOTALE.md` (sections 1 à 7).
3. `DOCUMENTATION_TOTALE.md` (règles 1 à 79), `MEMOIRE_CONVERSATIONS.md`, `REGLE_EXECUTION_PERMANENTE.md`, `BONNES_PRATIQUES.md`.
4. Constat de la session d'audit : `CAHIER_DES_CHARGES.md` annoncé comme créé mais absent du projet — le voici, réellement écrit dans la racine.

> **Avertissement de méthode :** ce document décrit une **cible**, pas un ordre de refonte. La mémoire du projet (Session 13) est formelle : le découpage monolithique du fichier principal a déjà provoqué une panne et une restauration complète. Toute évolution se fait **par adjonction vérifiée**, jamais par réorganisation d'un bloc en un coup.

### État réel constaté le 27 novembre 2026 (inventaire du code, non de la doc)

- Serveur : **Flask 3 + Gunicorn**, `wsgi.py`, port 5001; `src/online/online_app.py` (~2 300 lignes, 90+ routes) concentre routes, SQL, auth, JSON, proxy et statiques.
- Front : **HTML/CSS/JS vanilla**, `mobile/www/js/app.js` (~3 000 lignes), SPA servie sous `/mobile/`; pas de framework ni de `package.json`.
- Données : **SQLite** `data/community.db` + fichiers JSON (`admins.json`, `admin_tokens.json`, `reset_codes.json`, `amr_league.json`, `developer_notes.json`…). Sur Render gratuit, le disque n'est pas persistant : d'où la perte des données au redéploiement signalée dans le plan d'audit.
- Temps réel : **polling HTTP toutes les 2,5 s** vers `/api/online/state?after=…`. **Aucun WebSocket ni SSE** n'existe dans le code, malgré les mentions de la documentation. Présence dérivée de `last_seen` < 30 s.
- Mobile : WebView Android charge l'URL distante avec repli local; PWA (`manifest.webmanifest`, `sw.js` network-first) pour iPhone; Desktop Tkinter.
- **Divergence de version :** `mobile/www/version.json` annonce 2.1.6 / build 84 et `build.gradle` versionCode 75, alors que des APK jusqu'à v2.1.12 existent et que la documentation annonce 2.1.12 / build 94. À réconcilier avant toute nouvelle publication.
- **Tests :** 8 fichiers, **40 tests collectés** (la mémoire parlait de 39). Aucun test sur DM, brackets/finder, concurrence SQLite, service worker, PWA ou Android/WebView.
- **Fragilités à traiter sans refonte brutale :** `Access-Control-Allow-Origin: *`, pas de CSRF ni de rate-limiting sur la connexion, valeurs par défaut codées en dur pour le mot de passe admin et le code développeur, codes de reset en clair dans `reset_codes.json`, certaines routes admin acceptent un `admin`/`nick` fourni par le client, états globaux sans verrou sous plusieurs workers Gunicorn, dépendances `qrcode` et `Pillow` absentes de `requirements.txt`, `deploy_ready/` comme double source de vérité.
- La documentation décrit une architecture **FastAPI/WebSocket qui n'existe pas** : ce cahier corrige la cible sans modifier le code.

---

## 1. Vision et promesse

**Une seule phrase :** donner au joueur la même clarté, la même satisfaction tactile et le même rythme compétitif que Clash Royale, en tant que compagnon web/mobile — avec une communauté qui ne perd jamais ses données.

L'application ne prétend pas être le jeu de Supercell. Elle en reprend la **grammaire visuelle et la logique de progression** (arènes, couronnes, cartes, decks de 8, ligues, tournois, récompenses) pour aider le membre à :

1. **Comprendre** son compte (statistiques, coffres, combats).
2. **Mieux jouer** (génération de decks, Deck Wizard, analyses).
3. **Jouer ensemble** (messagerie, salons, tournois, grades, présence en direct).

**Principe de non-plagiat :** aucun logo, aucun nom de marque tierce, aucune image protégée réutilisée comme signature. L'identité reste **The Golden Beast**, calligraphie dorée et couronne propre.

---

## 2. Ce que le web de Clash Royale nous apprend aujourd'hui (référence live)

Observation faite le 26–27 novembre 2026 sur le site officiel. Ce n'est pas une application jouable dans le navigateur : c'est un site vitrine très maîtrisé, avec une boucle d'actualité et une communauté. Ce qui en ressort et ce qu'on transpose :

| Constat réel sur le site | Exigence pour The Golden Beast |
| --- | --- |
| Heroimmersif « Epic Real-Time Card Battles », logo doré, fond arène sombre | Écran d'accueil immersif, titre calligraphié animé, fond `#0A0E17`, **aucun élément déjà en place ne bouge** |
| Fil « Clash News » avec dates, vignettes, article mis en avant | Fil de nouveautés members-only, notes propres, professionnelles, datées, filtrées (règle 33/44) |
| Liens directs App Store / Google Play, réseaux sociaux, vidéos | Page d'installation unique : APK Android en QR code, PWA iPhone, raccourcis; une seule page ouverte à la fois |
| Article « Crown Series! » du 25/11/2026 : **Duels best-of-3**, **Duel Deck = 4 decks de 8 cartes, chaque carte utilisée une seule fois**, **Deck Wizard**, **13 ligues**, plafonds de niveau **11 → 16**, tournois **72 h** (ven. 09:00 UTC → lun. 09:00 UTC), classement King's League avec **départages** (moins de défaites, nets, adversaires battus, précocité) | Module Tournois / AMR League inspiré de cette structure : decks de duel, ligues, limites de niveau, fenêtres 72 h, classement et départages explicites. C'est la traduction fidèle du « même jeu », sans copier la marque |
| « Need a Hand Building your Decks? » : le Deck Wizard tient compte de la collection, d'une win condition choisie et des autres decks | Générateur de decks en 4 modes, avec contrainte d'unicité entre decks et explication « comment jouer » |

---

## 3. Identité visuelle et design system

### 3.1 Signature

- Titre **The Golden Beast** en calligraphie dorée métallisée : `#FFF3B0 → #F5C451 → #B87314`, contour `#1A1105`, ombre profonde, reflet `shimmer` doux.
- Couronne stylisée propre au projet, au-dessus de l'avatar dans « À propos ».
- Aucun identifiant technique ne change : chemin de sauvegarde `The Black Beast - SAUVEGARDE`, URL `the-black-beast.onrender.com`, clés `cr_*`, pseudo admin, code `Liban1998$`, `.env`.

### 3.2 Palette

| Usage | Valeur |
| --- | --- |
| Fond arène | `#0A0E17` |
| Panneaux | `#111827` |
| Tuiles/cartes | `#162033`, bordure `rgba(245,196,81,.25)` |
| Or royal (bouton principal) | `#FFD54F → #F59E0B`, bord inférieur `#92400E` |
| Bleu Supercell (bouton secondaire) | `#38BDF8 → #0284C7`, bord inférieur `#0369A1` |
| Commune / Rare / Épique | `#94A3B8` / `#FB923C` / `#C084FC` |
| Légendaire / Champion / Évolution | irisé `#2DD4BF` / `#FACC15` / `#E879F9` |

### 3.3 Composants obligatoires

- **Deck = 8 cases carrées**, grille compacte sans défilement,icônes cadrées (`contain`, ratio 1/1) avec nom français et suffixes Évolution/Héros. Pas de numéros visibles dans les cases.
- Boutons épais avec enfoncement de 2 px au clic, cibles tactiles ≥ 24 × 24 px, focus jamais masqué.
- Badges de grades Chef I → IV distincts, lisibles dans la liste des membres.
- Présence animée : vert connecté, orange inactif dans l'app, rouge déconnecté, violet en discussion.
- Bandeau de maintenance calligraphié avec point vert et ETA à droite ; verrouillage total en option; le propriétaire (`devRole = owner`, `localStorage.cr_owner`) voit tout.
- `prefers-reduced-motion` : désactive le shimmer et les transitions.
- **Règle d'immobilisme :** ouvrir le mode développeur ou recevoir une mise à jour ne déplace aucun élément, pas de reflow, place de la barre de défilement réservée.

---

## 4. Fonctionnalités et critères d'acceptation

Chaque fonction est livrée avec : modification → version/build/`noticeId` → tests → aperçu visible → déploiement → vérification local/Render → note membre professionnelle (règle 52).

### F1 — Compte, profil et sécurité

- Inscription/connexion par pseudo, liaison d'un seul `#TAG` Clash Royale, réinitialisation de mot de passe.
- Anonymisation par défaut : **jamais de token chez le membre**, aucune statistique personnelle affichée sans demande.
- Sessions persistantes (`data/admin_tokens.json`), jeton admin temporaire 24 h validé côté serveur via `/api/dev/unlock`, en-tête `X-Admin-Token`.
- Sécurité à consolider sans casser l'existant : CORS restrictif, CSRF, limite de tentatives sur la connexion, suppression des valeurs codées en dur, codes de reset hachés et à usage unique, contrôle serveur de toute action admin (jamais de `admin`/`nick` fourni par le client).
- **Acceptation :** connexion/inscription/réinit/messagerie repassent les 40 tests collectés après toute migration de données.

### F2 — Analyse du compte

- Profil joueur, coffres, combats, historique, cycle de coffres, avec cache TTL côté serveur.
- Le token API Clash Royale vit **uniquement** dans `.env` et sur Render, jamais dans l'APK ni dans un dépôt public.
- **Acceptation :** zéro secret dans le bundle mobile; les appels passent par le serveur.

### F3 — Decks et Deck Wizard

- 4 modes de génération; règles officielles : **8 cartes**, au maximum 2 évolutions, 2 héros, 3 spéciales; cartes niveau 16.
- Deep link `https://link.clashroyale.com/deck/fr?deck=...`, copie sur PC + QR code haute netteté, rappel que Évolutions/Héros s'activent manuellement après import.
- Deck Wizard façon Crown Series : génère depuis la collection, autour d'une win condition, en tenant compte des autres decks; pour le format Duel, **4 decks de 8 cartes sans aucune carte répétée**.
- Chaque archétype explique **comment attaquer**, avec 8 decks variés et noms de cartes.
- **Acceptation :** grille toujours carrée après mise à jour; `node --check` et `icon_check.py` verts.

### F4 — Tournois et AMR League

- Hub « Tournois Gratuits » : filtres gratuit/0 gemme, places disponibles, début imminent, mode de jeu, tournois de la communauté.
- Fiche tournoi : nom, badge, tag copiable en 1 clic, compteur `38 / 50` en direct, durée restante, statut, accès libre/protégé, bouton « Rejoindre ».
- Création par tout membre connecté : titre, tag, mot de passe masqué, capacité 50/100/200/1000, heure de début, règles; publication instantanée dans le flux et annonce dans `#tournois`.
- Structure compétitive inspirée de Crown Series : Duels best-of-3, ligues, plafonds de niveau, sessions 72 h, classement avec départages explicites, tournoi spécial réservé au propriétaire, classement par pays/langue.
- Suppression instantanée par le créateur ou l'admin; le tournoi d'exemple épinglé ne doit jamais réapparaître.
- **Acceptation :** création → publication → rejoindre → classement → suppression, sans réapparition.

### F5 — Messagerie complète (priorité sociale)

- Salons thématiques `#général`, `#partage-decks`, `#tournois-gratuits`, `#aide-bot`; **DM 1-à-1** entre membres, chefs et admin; **Messages enregistrés** personnels (cloud privé).
- Texte riche, mentions `@pseudo`, **réponse par citation**, **transfert** vers un autre salon/ami, **épinglage** en tête de salon — interface à finir proprement, pas à moitié.
- **« @pseudo est en train d'écrire… »** et **« enregistre un vocal… »**, avec expiration courte côté serveur.
- Accusés discrets : `✓` envoyé, `✓✓` distribué/lu, calculés côté serveur et non simulés côté client.
- Notes vocales (forme d'onde, minuteur, vitesses 1x/1.5x/2x), images multiples avec légende, vidéos, fichiers avec icône/nom/taille, encart deck interactif dans le chat.
- Traduction automatique des messages en temps réel, 7 langues, sans abréger le propos.
- Envoi de fichiers/vocaux par chefs **uniquement sur autorisation individuelle** du développeur; refus serveur sans autorisation.
- Archivage intelligent : 100 ou 200 derniers messages affichés (seuil admin), le reste `is_archived = true` **sans suppression jamais**, bouton « Charger les archives », recherche par mot/auteur/type.
- **Acceptation :** présence, typing, reçus, réponse/transfert/épinglage, archives et permissions vérifiés par un script de non-régression social.

### F6 — Bot « The Golden Beast Guide »

- Membre vérifié `[BOT]` dans la messagerie **et** bouton flottant doré.
- Message de bienvenue **automatique** à la création de compte, en calligraphie dorée, avec visite guidée interactive en 4 étapes.
- Manuel en 5 chapitres : TAG/stats/coffres · decks/deep link · tournois · messagerie · grades.
- Commandes : `/aide` ou `/manuel`, `/deck #TAG`, `/coffres #TAG`, `/tournois`, `/regles`.
- **Acceptation :** un compte tout juste créé reçoit le message une seule fois, même après redéploiement.

### F7 — Grades et permissions

- Niveaux : 0 membre, 1 Chef Assistant, 2 Chef Modérateur, 3 Chef Opérationnel, 4 Chef Exécutif, 5 Administrateur.
- Seuils : mute 2, archive/épingle 3, ban/kick 4, promotion 5. Promotion **uniquement par l'admin**, maximum Chef IV; rétrogradation d'**un seul grade à la fois**.
- Aucun membre ni chef n'accède aux sources, à `.env`, aux réglages sensibles ou à la racine.
- **Acceptation :** matrice RBAC testée côté serveur pour chaque action sensible.

### F8 — Temps réel, présence et notifications

- Présence en direct, entrées/sorties visibles chez le développeur avec son distinctif; console claire avec thème choisissable.
- Notifications permanentes et cumulatives, badge rouge avec nombre de messages, effacement réservé au développeur.
- Notes de mise à jour filtrées : aucun sujet Android/Play Store/signature/virus chez les membres.
- **Acceptation :** chaîne de mise à jour temps réel intacte après toute migration (règle 48), `noticeId` incrémenté.

### F9 — Mises à jour automatiques

- Interrogation de `/api/version` toutes les 60 s par les APK installés; ancienne version détectée → barre dorée avec compte à rebours 60 s → rechargement automatique, sans bouton manuel et sans réinstallation.
- Service worker **réseau d'abord pour tout**; cache hors ligne seulement; nom de cache versionné par `publish_release.py`.
- Une seule version affichée partout : `mobile/www/version.json`, local `:5001`, Render, APK, `deploy_ready`.
- **Acceptation :** `/api/version` local et Render identiques; un téléphone en 4G voit la nouvelle version.

### F10 — Confort et plateformes

- 7 langues (dont arabe, anglais, espagnol), 5 thèmes personnels (ciel, nuit, bleu, rouge, vert) stockés dans `localStorage.cr_theme`, propres à l'appareil.
- Sons optionnels : clic royal, coffre, notification, alerte tournoi; musique de fond calme dans l'esprit Clash Royale, activable/désactivable en un clic.
- Livrables : site web, console admin, APK Android, PWA iPhone (manifest + SW + icônes + `INSTALLER_IPHONE_PWA.html/.txt`), page `/mobile/install/` avec les deux QR codes, raccourci Windows.
- Séparation ordinateur / téléphone : `desktop-only` / `mobile-only`, raccourcis clavier sur PC, cinq appuis sur le badge de version sur mobile.

---

## 5. La bonne architecture (cible)

### 5.1 Les six règles d'or

1. **Une seule source de vérité : le serveur + une base durable.** Comptes, sessions, messages, grades, arènes et tournois sont persistés côté serveur. Le redéploiement ne doit **jamais** remettre à zéro la communauté : le SQLite actuel (`data/community.db`) reste la source de travail, mais il doit être adossé à un stockage persistant (Bolt/PostgreSQL ou volume disque persistant sur Render), avec migration vérifiée, reprise automatique en cas d'échec et repli sur les fichiers JSON/SQLite actuels.
2. **Le secret ne sort jamais du serveur.** Token Clash Royale dans `.env`/Render uniquement; code admin validé serveur; le mobile ne stocke qu'un identifiant de session non sensible.
3. **Un contrat d'API explicite et versionné.** Schémas typés pour chaque requête/réponse (`/api/version`, `/api/dev/unlock`, `/api/chat/*`, `/api/tournaments/*`, `/api/amr/*`, `/api/developer/notes`). Le front consomme le contrat, il ne devine pas la forme des données.
4. **Un seul bus temps réel, introduit sans couper le polling.** Présence, typing, reçus, messages et maintenance passent progressivement par un gestionnaire d'événements typés, avec heartbeats et TTL. Le polling 2,5 s reste opérationnel jusqu'à la bascule vérifiée; WebSocket ou SSE n'est qu'un transport possible derrière ce bus. Règle 48 : la chaîne de mise à jour temps réel n'est jamais interrompue.
5. **Des couches découplées, pas un gros fichier.** Interface (web/APK/PWA) → contrat API → services métier (auth, deck, chat, tournois, bot) → accès données → infrastructure. Un changement dans une couche n'impose pas de réécrire les autres.
6. **Ajouter, ne pas réorganiser d'un coup.** Nouveaux modules **à côté** de l'existant, tests de contrat d'abord, bascule progressivement. Leçon Session 13 : un découpage « propre » fait d'un seul tenant a cassé l'application.

### 5.2 Schéma cible

```
Interface         web / APK Android / PWA iPhone / console admin
                  design system + adaptateurs plateforme
        ↕  contrat API versionné (schémas typés)
Serveur           auth · deck engine · chat · tournois · bot guide · admin
        ↕  services métier (stateless, testables)
Données           base durable : users · sessions · channels · messages ·
                  receipts · archives · tournaments · decks · roles · audits
        ↕  adaptateur de stockage + repli fichiers
Infrastructure   Render · HTTPS · secrets · CI · sauvegarde miroir
Temps réel        bus d'événements unique (présence, typing, reçus, chat, maintenance)
```

### 5.3modèle de données minimum

- `users` (pseudo, tag, grade, préférences), `sessions` (jetons, expiration), `channels` et `channel_members`,
- `messages` (auteur, salon/DM, parent pour réponse, épinglé, transféré, type média, horodatage),
- `message_receipts` (envoyé/distribué/lu par membre), `typing_events` (TTL court),
- `archives` (messages archivés,Jamais supprimés), `tournaments`, `decks`, `roles_audit`, `developer_notes`.
- **Migration :** copie des données vivantes vers la base durable, vérification d'égalité, reprise automatique en cas d'échec, repli sur les fichiers existants. Aucune perte, aucun double compte.

### 5.4 Qualité et livraison

- Contrôles obligatoires : `python scripts/boot_check.py`, `python scripts/quality_check.py`, `python -m pytest -q` (40 tests collectés), `node --check`, `python -m py_compile`, `icon_check.py`. Ajouter `qrcode` et `Pillow` à `requirements.txt` avant de considérer la livraison complète.
- Analyse finale en 9 points (règle 56) : versions identiques partout, synchronisation, tests verts, zéro erreur console/JS/Python, notes membres filtrées, cadrage/responsive/lisibilité, données persistantes, temps réel intact, sauvegarde faite.
- Script de non-régression social exécuté à chaque publication : connexion, messagerie, présence, salons répondent.
- Sauvegarde **une seule**, à la fin, une fois les fichiers stabilisés : `robocopy … "C:\Users\youssef\Desktop\The Black Beast - SAUVEGARDE" /MIR`, vérifiée par `/L`.
- Page de suivi `mobile/www/travail.html` ouverte et focalisée pendant le travail, une seule page à la fois.
- Déploiement : ./avec l'accord explicite de Youssef; chaque changement est annoncé par une note membre simple et professionnelle (règle 52).

---

## 6. Exigences non fonctionnelles

| Domaine | Exigence |
| --- | --- |
| Performance | Fil de chat fluide à 60 FPS avec 100/200 messages affichés; images intégrées pour économiser la 4G |
| Disponibilité | Repli hors ligne; reprise automatique de la base; gardien Render toutes les 10 min |
| Sécurité | HTTPS uniquement, permissions Android inutiles retirées, clé de release, jamais de token dans l'APK |
| Confidentialité | Pseudo seul, anonymisation par défaut, messages enregistrés privés, aucun sujet interne dans les notes membres |
| Accessibilité | WCAG 2.2 AA : cibles tactiles, `aria-live`, focus visible, pas de zoom désactivé, `prefers-reduced-motion` |
| Internationalisation | 7 langues, traduction temps réel sans troncature, noms de cartes en français |
| Compatibilité | Même `applicationId` et même signature Android; `id` PWA jamais modifié; un seul paquet, une seule app |

---

## 7. Limites assumées

- Aucun vrai matchmaking joueur contre joueur en temps réel sans serveur de jeu dédié : l'application gère des **tournois et des compétitions communautaires**, pas un moteur de battle.
- Pas de publication Google Play sans compte développeur et accord explicite; l'avertissement Android « source inconnue » reste tant que l'APK n'est pas distribué par le store.
- iPhone : PWA immédiate; un vrai IPA signé exige compte Apple, certificats et macOS/Xcode.
- Aucune utilisation de logo ou de marque Supercell comme signature de l'application.

---

## 8. Feuille de route (petites étapes, dans cet ordre)

| Phase | Contenu | Pourquoi en premier |
| --- | --- | --- |
| **P0 — Fondation** | Inventaire complet; réconciliation des versions; migration vers la base durable avec repli; non-régression sur la chaîne de mise à jour; 40 tests | Sans données persistantes ni version unique, tout le reste est fragile |
| **P1 — Social** | Typing + accusés de lecture; message de bienvenue du bot; réponse/transfert/épinglage; badges Chef I-IV; salons et DM | C'est le secteur le plus attendu et le plus incomplet |
| **P2 — Compétition** | Deck Wizard façon Crown Series, duels 4×8, ligues, 72 h, classement et départages | Donne au produit sa colonne vertébrale « Clash Royale » |
| **P3 — Confort** | Sons, thèmes, 7 langues, traduction,QR/installation, console admin | Après la fiabilité et le jeu |
| **P4 — Protection** | Script de non-régression social, analyse 9 points, sauvegarde unique, doc et mémoire | Verrouille les acquis |

---

## 9. Définition de « terminé »

Une fonction n'est déclarée terminée que si **toutes** les cases sont cochées :

- [ ] Code modifié par adjonction, architecture existante intacte;
- [ ] version/build/`noticeId` incrémentés partout;
- [ ] tests, `boot_check`, `quality_check`, `node --check` verts;
- [ ] aperçu visible dans la page de travail en direct;
- [ ] local et Render renvoient la même `/api/version`;
- [ ] aucune erreur console/JS/Python, aucun débordement ni déplacement d'écran;
- [ ] note membre professionnelle et filtrée publiée;
- [ ] script de non-régression social vert (connexion, messagerie, présence, salons);
- [ ] sauvegarde miroir unique vérifiée, documentation et mémoire mises à jour.

---

*Document établi à partir du web officiel observé en direct et de la mémoire durable du projet. Il remplace l'intention non matérialisée du session précédente sans modifier le code applicatif.*
