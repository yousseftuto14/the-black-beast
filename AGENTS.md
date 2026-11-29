# Règles du projet (à copier à la racine du site)

## Principe général : une seule source de vérité

- Modifie **toujours** la source de vérité (schéma de base de données, templates Pug,
  données sources, feuilles de style source), jamais un fichier généré.
- Après une modification, régénère les artefacts dérivés avant de vérifier le résultat.

## Procédure obligatoire après chaque modification

1. Régénère : `npm run generate` (base de données, pages générées, types, assets).
   Si ce script n'existe pas, crée-le et documente-le.
2. Vérifie : `npm run check`. Ce script enchaîne génération, build, lint et tests.
   Il doit se terminer avec un code de sortie 0.
3. Si `npm run check` échoue, lis la sortie stdout/stderr, corrige la cause
   **dans la source de vérité**, puis relance jusqu'à ce que tout passe.
4. Ne jamais ignorer une erreur de build, de migration ou de test.

## Cohérence de l'ensemble du site

- Une modification de structure (champ, route, composant, variable de style) doit
  être répercutée partout : schéma, code, templates, tests et documentation.
- Utilise `grep` / `glob` pour trouver tous les endroits qui référencent l'élément
  modifié avant de considérer la tâche terminée.
- Pour une modification visuelle, utilise l'outil de prévisualisation des images
  (`show-img`) ou le navigateur intégré pour confirmer le rendu.

## En cas de doute

Pose une question plutôt que de deviner une convention métier.


## Règles maîtres 1 à 255 (session unique, agents synchronisés)

- Les règles 1 à 255 définies dans `DOCUMENTATION_TOTALE.md` remplacent toutes les règles antérieures.
- Une seule session unique pilote les deux volets : applications et site/GitHub/Microsoft Edge.
- Source de vérité unique : aucune divergence de version, compteur, lien ou nom de projet n'est tolérée.
- Toute action d'un agent est répercutée puis vérifiée dans Microsoft Edge par l'autre agent.
- Le flux direct reste actif dès la seconde zéro, sans gel ni fermeture prématurée.
- Les suggestions professionnelles doivent etre presentees via un outil interactif de selection multiple reellement cochable (outil `question`, `multiple: true`), jamais sous forme de simples cases Markdown `[ ]` non cliquables. L'utilisateur coche lui-meme ; aucune suggestion n'est imposee ni pre-cochee par l'agent.

## Synchronisation profil GitHub et site (regle capitale 257)

- A chaque mise a jour, mettre a jour le profil GitHub (README) ET le site yousseftuto14.github.io, verifier dans Microsoft Edge, consigner dans les notes.


## Suggestions reellement cochables (regle capitale 258)

- Toute liste de suggestions professionnelles en fin de tache doit etre presentee avec un formulaire interactif a selection multiple (`question`, `multiple: true`), et non avec des cases Markdown `[ ]`.
- Les choix retenus par Youssef sont appliques, puis consignes en append-only dans `DOCUMENTATION_TOTALE.md`, `DOCUMENTATION_SUIVI_AGENT.md`, `MEMOIRE_CONVERSATIONS.md`, `SUGGESTIONS_PROFESSIONNELLES.md`, `data/agent_suivi.json` et leurs copies.
- Rotation du PAT et cle privee GPG restent des actions externes a Youssef, enregistrees mais non prioritaires : aucun jeton ni cle n'est affiche, stocke ou invente par l'agent.
# Règles du projet (à copier à la racine du site)

## Principe général : une seule source de vérité

- Modifie **toujours** la source de vérité (schéma de base de données, templates Pug,
  données sources, feuilles de style source), jamais un fichier généré.
- Après une modification, régénère les artefacts dérivés avant de vérifier le résultat.

## Procédure obligatoire après chaque modification

1. Régénère : `npm run generate` (base de données, pages générées, types, assets).
   Si ce script n'existe pas, crée-le et documente-le.
2. Vérifie : `npm run check`. Ce script enchaîne génération, build, lint et tests.
   Il doit se terminer avec un code de sortie 0.
3. Si `npm run check` échoue, lis la sortie stdout/stderr, corrige la cause
   **dans la source de vérité**, puis relance jusqu'à ce que tout passe.
4. Ne jamais ignorer une erreur de build, de migration ou de test.

## Cohérence de l'ensemble du site

- Une modification de structure (champ, route, composant, variable de style) doit
  être répercutée partout : schéma, code, templates, tests et documentation.
- Utilise `grep` / `glob` pour trouver tous les endroits qui référencent l'élément
  modifié avant de considérer la tâche terminée.
- Pour une modification visuelle, utilise l'outil de prévisualisation des images
  (`show-img`) ou le navigateur intégré pour confirmer le rendu.

## En cas de doute

Pose une question plutôt que de deviner une convention métier.


## Règles maîtres 1 à 255 (session unique, agents synchronisés)

- Les règles 1 à 255 définies dans `DOCUMENTATION_TOTALE.md` remplacent toutes les règles antérieures.
- Une seule session unique pilote les deux volets : applications et site/GitHub/Microsoft Edge.
- Source de vérité unique : aucune divergence de version, compteur, lien ou nom de projet n'est tolérée.
- Toute action d'un agent est répercutée puis vérifiée dans Microsoft Edge par l'autre agent.
- Le flux direct reste actif dès la seconde zéro, sans gel ni fermeture prématurée.
- Les suggestions professionnelles cochables restent obligatoires en fin de projet et dans l'application.
