# MASTERCLASS_THE_BLACK_BEAST.md — Spécification Complète Niveau Studio (RoyaleAPI+ × Telegram × Tournois × Bot Guide)

## 1. Identité Visuelle Royale & Charte Graphique (« THE BLACK BEAST »)

L'interface doit reproduire l'impact visuel, la clarté tactile et le prestige d'un jeu **Supercell / Clash Royale**, tout en conservant l'identité propre de **THE BLACK BEAST** (aucun plagiat de logo ou de marque tierce).

### Signature & Calligraphie Dorée « THE BLACK BEAST »
- **En-tête principal & Bannière de Maintenance** :
  - Titre principal rendu en **calligraphie royale dorée métallisée** (`THE BLACK BEAST`) avec dégradé or (`#FFF3B0` → `#F5C451` → `#B87314`), contour sombre net (`#1A1105`), ombre portée profonde et reflet lumineux subtil animé (shimmer doux non agressif).
  - Typographies : police d'affichage épaisse et héroïque style Clash (`Cinzel Decorative` / `Lilita One` / `Montserrat ExtraBold`) pour les titres, badges et chiffres de trophées ; police ultra-lisible (`Inter` / `Plus Jakarta Sans`) pour les statistiques, le chat et les manuels.
- **Palette de Couleurs Officielle de l'Application** :
  - **Fond Arène Sombre** : `#0A0E17` (fond principal) et `#111827` (panneaux).
  - **Cartes & Tuiles Royales** : `#162033` avec bordure biseautée dorée ou bleue (`1px solid rgba(245, 196, 81, 0.25)`), effet d'élévation au survol (`translateY(-2px)`).
  - **Boutons Tactiles Style Clash Royale** :
    - Bouton Action Principale (ex. *Générer Deck*, *Ouvrir dans Clash Royale*, *Rejoindre Tournoi*) : dégradé **Or Royal** (`#FFD54F` → `#F59E0B`) ou **Bleu Supercell** (`#38BDF8` → `#0284C7`) avec bordure inférieure 3D épaisse (`border-bottom: 4px solid #92400E` ou `#0369A1`) qui s'enfonce au clic (`active:translateY(2px)`).
  - **Couleurs de Rareté des Cartes** :
    - Commune : `#94A3B8` (Bleu-gris acier)
    - Rare : `#FB923C` (Orange cuivre)
    - Épique : `#C084FC` (Violet royal)
    - Légendaire : `#2DD4BF` / Arc-en-ciel irisé
    - Champion : `#FACC15` (Or pur brillant)
    - Évolution : `#E879F9` (Magenta/Violet électrisant avec icône losange Évo)

### Icônes & Assets Officiels Haute Définition
- Intégrer les visuels officiels des cartes (normales + cadres dorés + cadres Évolution), des coffres, des arènes et des badges de clans issus du dépôt open-source **`RoyaleAPI/cr-api-assets`** (stockés localement dans `frontend/assets/cr/` pour un chargement instantané à 0 latence).
- Ajouter un **système de retour sonore optionnel** (activable/désactivable en un clic dans la barre supérieure : clic bouton royal, ouverture coffre, notification message, alerte tournoi).

---

## 2. Ouverture Directe dans Clash Royale (Deep Link + QR Code)

Dès qu'un utilisateur génère un deck (via l'IA, le Deck Builder ou un deck partagé dans le chat/tournoi) :
1. **Bouton « Ouvrir dans Clash Royale »** :
   - Génère automatiquement le lien profond officiel Supercell :
     `https://link.clashroyale.com/deck/fr?deck=ID1;ID2;ID3;ID4;ID5;ID6;ID7;ID8`
     *(où chaque `ID` est l'identifiant numérique officiel à 8 chiffres de la carte : `260000xx` pour les troupes, `270000xx` pour les bâtiments, `280000xx` pour les sorts)*.
   - **Sur téléphone / APK Android** : un tap ouvre directement l'application Clash Royale installée et propose d'importer les 8 cartes dans un emplacement de deck.
   - **Sur PC / Windows** : affiche un bouton de copie directe + génère instantanément un **QR Code haute netteté** à l'écran permettant de scanner avec la caméra du téléphone pour ouvrir le deck immédiatement dans le jeu.
   - Affiche clairement les cartes **Évolution** et **Troupe de Tour** recommandées à activer manuellement après l'import (limitation native du protocole Supercell).

---

## 3. Hub « Tournois Gratuits » (Création Libre & Recherche Temps Réel)

Un onglet dédié bien visible dans la barre principale avec badge doré : **« Tournois Gratuits »**.

### Fonctionnalités du Module Tournois
1. **Exploration des Tournois Gratuits Ouverts (API Officielle + Communauté)** :
   - Interroge l'endpoint officiel `GET https://api.clashroyale.com/v1/tournaments` combiné aux tournois publiés par les membres de l'application.
   - Filtres instantanés : **Gratuits uniquement (0 gemme)**, **Places disponibles**, **Tournois de la communauté THE BLACK BEAST**, **Début imminent**, **Mode de jeu** (Classique, Triple Élixir, Mort Subite, Tirage).
   - Chaque carte de tournoi affiche :
     - Nom du tournoi & Badge
     - Tag officiel (`#XXXXXXXX`) avec bouton **« Copier le Tag »** en 1 clic
     - Compteur de places en direct (`ex. 38 / 50 joueurs`) avec barre de progression
     - Durée restante & Statut (`En préparation`, `En cours`, `Terminé`)
     - Indicateur **Mot de passe** (`Libre d'accès` ou `Protégé — réservé aux membres`)
     - Bouton tactile doré **« Rejoindre le Tournoi »** (affiche la marche à suivre directe + copie automatique du tag pour le coller dans l'onglet Tournois de Clash Royale).
2. **Création Gratuite de Tournoi par les Utilisateurs** :
   - Formulaire simple permettant à tout membre connecté de publier gratuitement son tournoi sur la plateforme :
     - Titre du tournoi, Tag Clash Royale (`#...`), Mot de passe éventuel (masqué jusqu'au clic sur *Rejoindre*), Capacité (`50`, `100`, `200`, `1000`), Heure de début, Règles/Récompenses communautaires.
   - Publication instantanée dans le flux en direct et annonce automatique dans le salon `#tournois` du chat.
   - Les **Chefs (Niveaux 2 à 4)** et l'**Administrateur** peuvent épingler les tournois officiels du clan/communauté en tête de liste.

---

## 4. Messagerie Complète Style Telegram / WhatsApp (Salons, Privé, Fichiers, Vocaux & Archives)

Une messagerie ultra-fluide intégrée latéralement (sur PC) ou en plein écran tactile (sur mobile/APK), pensée avec le confort de **Telegram** et **WhatsApp** :

### Architecture de la Messagerie
- **Conversations multiples** :
  - Salons communautaires thématiques : `#général`, `#partage-decks`, `#tournois-gratuits`, `#aide-bot`.
  - **Messages Privés (DM)** 1-à-1 entre membres, Chefs et Administrateur.
  - **Messages Enregistrés (Cloud Personnel)** : un espace privé propre à chaque utilisateur (façon *Messages enregistrés* de Telegram) pour sauvegarder ses propres decks, fichiers, notes et vocaux.
- **Tous les formats de médias et fichiers supportés** :
  - **Texte riche** : emojis, mentions `@pseudo`, réponses par glissement/clic (citation du message parent), transfert de message vers un autre salon/ami, épinglage en haut du salon.
  - **Notes vocales** : enregistrement microphone avec forme d'onde animée, minuteur, lecture intégrée avec barre de progression et sélecteur de vitesse (`1x`, `1.5x`, `2x`).
  - **Photos & Galeries** : envoi multiple d'images (`JPG`, `PNG`, `WEBP`, `GIF`), aperçu avant envoi avec légende, visionneuse plein écran zoomable (Lightbox).
  - **Vidéos** : lecteur vidéo intégré fluide avec contrôle du volume, plein écran et téléchargement.
  - **Fichiers & Documents (façon Telegram)** : envoi libre de fichiers (`.zip`, `.pdf`, `.txt`, `.json`, `.csv`, `.cfg`, configurations, sauvegardes de decks) avec icône selon l'extension, nom du fichier, taille exacte (`ex. 2.4 Mo`) et bouton de téléchargement direct.
  - **Cartes Interactives Clash Royale dans le Chat** : coller un lien de deck ou un `#TAG` génère automatiquement un encart visuel interactif avec les 8 cartes et le bouton *Ouvrir dans Clash Royale*.
- **Indicateurs de statut en temps réel (WebSockets)** :
  - Statut **En ligne** (pastille verte lumineuse) ou **Vu récemment** (horodatage).
  - Indicateur **« @pseudo est en train d'écrire... »** ou **« enregistre un vocal... »**.
  - Accusés de réception discrets (`✓` envoyé, `✓✓` distribué/lu).
- **Archivage Automatique Intelligent (Seuil 100 ou 200 messages — Zéro Suppression)** :
  - Le fil actif affiche les **100** ou **200** derniers messages (seuil configurable par l'Admin) pour garantir une fluidité parfaite à 60 FPS.
  - Tout message dépassant ce seuil bascule automatiquement dans les **Archives** (`is_archived = true`) sans jamais être supprimé.
  - Bouton **« Charger les archives précédentes ↑ »** + moteur de recherche par mot-clé, auteur ou type (`Vocaux`, `Photos`, `Vidéos`, `Fichiers`, `Decks`).

---

## 5. Le Bot Assistant Intégré : « THE BLACK BEAST GUIDE »

Un assistant intelligent intégré nativement dans l'application (accessible via un bouton flottant doré en bas à droite **et** présent comme membre officiel vérifié `[BOT]` dans la messagerie).

### Rôle & Capacités du Bot
1. **Accueil Automatique des Nouveaux Utilisateurs** :
   - Dès qu'un nouveau membre crée un compte, **THE BLACK BEAST GUIDE** lui envoie un message de bienvenue personnalisé en calligraphie dorée et lui propose une visite guidée interactive en 4 étapes.
2. **Manuel Complet & Interactif de l'Application** :
   - Contient la documentation claire, illustrée et organisée de chaque module de la plateforme :
     - *Chapitre 1* : Lier son `#TAG` Clash Royale et lire ses statistiques + cycle de coffres.
     - *Chapitre 2* : Générer un deck adapté à ses niveaux de cartes et l'ouvrir directement dans Clash Royale.
     - *Chapitre 3* : Créer ou rejoindre un **Tournoi Gratuit**.
     - *Chapitre 4* : Utiliser la messagerie Telegram/WhatsApp (vocaux, fichiers, archives, messages enregistrés).
     - *Chapitre 5* : Comprendre les grades (Membre, Chefs Niveaux 1 à 4, Administrateur).
3. **Commandes Rapides Instantanées (dans le chat ou la barre du Bot)** :
   - `/aide` ou `/manuel` : affiche le sommaire interactif cliquable.
   - `/deck #TAG` : analyse le profil du joueur et génère immédiatement son meilleur deck avec bouton d'ouverture dans Clash Royale.
   - `/coffres #TAG` : affiche ses prochains coffres.
   - `/tournois` : liste les tournois gratuits ouverts à l'instant.
   - `/regles` : affiche les règles de la communauté.

---

## 6. Hiérarchie des Rôles, Visibilité En Ligne & Sécurité Absolue de la Racine

- **Visibilité réciproque** :
  - L'**Administrateur (THE BLACK BEAST)** voit tous les membres et Chefs connectés en temps réel.
  - Les **Membres** et **Chefs** voient également lorsque l'**Administrateur** est en ligne, ainsi que les autres membres actifs.
- **Protection stricte de l'application** :
  - Aucun membre ni Chef (même Niveau 4) ne peut modifier les fichiers racine, le code source, les variables `.env` ou la structure de l'application.
- **Échelle de Promotion (contrôlée uniquement par l'Administrateur)** :
  - **Niveau 0 — Membre** : accès complet aux outils Clash Royale, tournois gratuits, bot manuel et messagerie multimédia.
  - **Niveau 1 — Chef Assistant** : badge Chef I, aide aux nouveaux, signalement prioritaire.
  - **Niveau 2 — Chef Modérateur** : badge Chef II, suppression de messages/médias hors charte, avertissements, mute temporaire.
  - **Niveau 3 — Chef Opérationnel** : badge Chef III, gestion des tournois épinglés, validation des guides/decks, expulsion temporaire de salon.
  - **Niveau 4 — Chef Exécutif** : badge Chef IV, contrôle opérationnel complet de l'animation et de la modération communautaire (sans aucun accès au code source ni aux fichiers racine, et sans pouvoir toucher à l'Administrateur).
  - **Administrateur Suprême** : contrôle total sur tous les niveaux, le mode maintenance (avec bannière dorée personnalisable), les paramètres globaux et l'architecture.

---

## 7. Architecture Technique Complète (Prête Web + Windows EXE + Android APK)

```text
/
├── MASTERCLASS_THE_BLACK_BEAST.md
├── .env.example
├── requirements.txt
├── backend/
│   ├── main.py                  # FastAPI + WebSockets + fichiers statiques + uploads sécurisés
│   ├── config.py                # Variables d'environnement & seuils (archive 100/200)
│   ├── database.py              # SQLAlchemy (Users, Roles, Messages, Archives, Tournaments, SavedDecks)
│   ├── auth.py                  # JWT, bcrypt, guards stricts Admin / Chef 1-4 / Membre
│   ├── clash_api.py             # API officielle Clash Royale (joueurs, coffres, combats, clans, tournois) + cache TTL
│   ├── deck_engine.py           # Moteur IA de recommandation selon niveaux + générateur deep link Clash Royale
│   ├── bot_guide.py             # Moteur du Bot « THE BLACK BEAST GUIDE » (manuel interactif + commandes /...)
│   ├── realtime.py              # Gestionnaire WebSockets (présence, typing, chat, vocaux, fichiers, maintenance)
│   └── routes/
│       ├── auth_routes.py       # Inscription, connexion, profil, liaison #TAG
│       ├── cr_routes.py         # Profil, coffres, combats, deck builder, recommandations IA
│       ├── tournament_routes.py # Tournois gratuits (recherche API + création/rejoindre communauté)
│       ├── chat_routes.py       # Salons, DM, upload photos/vidéos/vocaux/fichiers, archivage auto, recherche
│       ├── bot_routes.py        # Manuel structuré & commandes du Bot THE BLACK BEAST GUIDE
│       └── admin_routes.py      # Promotions Niveaux 1-4, mode maintenance calligraphie or, supervision
└── frontend/
    ├── index.html               # Interface SPA royale responsive (Desktop + Mobile + APK/EXE)
    ├── assets/
    │   ├── cr/                  # Icônes officielles cartes, coffres, arènes, badges (cr-api-assets)
    │   └── sounds/              # Effets sonores royaux optionnels (clic, notification, coffre)
    ├── css/
    │   └── royal_theme.css      # Design Clash Royale+, calligraphie dorée THE BLACK BEAST, boutons 3D
    └── js/
        ├── config.js            # URL API/WS centralisée (compatible Capacitor APK & Tauri EXE)
        ├── sound.js             # Gestionnaire audio tactile optionnel
        ├── auth.js              # Connexion, rôles, badges Chef 1-4, liste membres en ligne
        ├── clash.js             # Explorateur joueur, coffres, combats, Deck Builder + Deep Link & QR Code
        ├── tournaments.js       # Hub Tournois Gratuits (créer, filtrer, copier tag, rejoindre)
        ├── chat.js              # Messagerie style Telegram/WhatsApp (vocaux, fichiers, médias, archives)
        ├── bot_guide.js         # Interface flottante + salon du Bot THE BLACK BEAST GUIDE & Manuel
        └── admin.js             # Panneau Administrateur & contrôle maintenance en direct