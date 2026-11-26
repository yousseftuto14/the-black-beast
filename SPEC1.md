# AGENTS.md — Clash Royale AI Deck Builder & Account Analyzer

## 1. Objectif du projet
Construire une application compagnon intelligente pour Clash Royale capable d'analyser le profil d'un joueur, le niveau de ses cartes, ses évolutions disponibles, son deck actuel et l'historique de ses combats récents via l'API officielle Clash Royale, puis de générer des decks optimisés et des conseils stratégiques via un moteur d'IA / règles de synergie.

## 2. Ce que fait le logiciel (Principe)
- **Connexion API** : récupère les données d'un joueur à partir de son `playerTag` (ex. `#QGRJ0CY` en encodant `#` en `%23`) avec un token d'authentification Bearer depuis `developer.clashroyale.com` (en respectant la liste d'IP autorisées et le rate-limiting).
- **Audit du compte & du deck actuel** :
  - Calcule le coût moyen en élixir, l'équilibre attaque / défense / anti-air / sorts / win condition / cycle.
  - Identifie les cartes sous-évoluées ou mal adaptées à la progression du compte.
  - Analyse le `battlelog` (25 derniers matchs) pour repérer les patterns de victoires/défaites, les types de decks adverses problématiques et la régularité.
- **Générateur de decks IA** :
  - Propose plusieurs decks cohérents basés en priorité sur les cartes et niveaux possédés par le joueur.
  - Permet de verrouiller des cartes obligatoires (ex. une win condition ou une carte favorite) et d'exclure certaines cartes.
  - Explique brièvement le plan de jeu, les synergies clés et les faiblesses de chaque deck proposé.

## 3. Résultat attendu (La fin / Livrable)
Un projet propre, modulaire et fonctionnel comprenant :
1. Un module client API Clash Royale gérant les erreurs HTTP, le cache local et les variables d'environnement (`.env`, jamais commité).
2. Un moteur d'analyse de compte et de deck retournant un diagnostic structuré (JSON + affichage clair).
3. Un module de recommandation/génération de decks avec option de verrouillage de cartes et analyse IA.
4. Une interface utilisable (CLI et/ou application web/mobile selon la stack choisie) permettant de saisir un tag joueur, lancer l'analyse et consulter les decks générés.
5. Un `README.md` expliquant l'installation, la configuration de la clé API et l'exécution étape par étape.

## 4. Endpoints principaux de l'API officielle à exploiter
- `GET /v1/cards` : catalogue complet des cartes et évolutions.
- `GET /v1/players/{playerTag}` : trophées, niveau, arène, clan, deck actuel et collection de cartes avec niveaux/évolutions.
- `GET /v1/players/{playerTag}/battlelog` : historique récent des combats pour analyser le style de jeu et les matchups.

## 5. Règles de travail pour l'agent OpenCode
- Toujours séparer la couche accès API, la logique métier (analyse & deck building) et l'interface.
- Protéger les clés API via `.env` et fournir un `.env.example`.
- Gérer proprement les cas limites (tag introuvable, clé invalide, IP non autorisée, limite de requêtes, historique vide).
- Procéder par étapes incrémentales et tester chaque module avant de passer au suivant.