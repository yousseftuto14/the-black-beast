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


## Règle capitale — suggestions professionnelles cochables

- À la fin de **chaque projet ou tâche**, l'agent doit proposer à Youssef une liste de suggestions professionnelles pertinentes, **sélectionnables simultanément** (cases à cocher, choix multiple), jamais une seule suggestion imposée.
- Ces suggestions doivent viser l'amélioration continue du site : mise à jour native, sécurité, SEO, organisation GitHub, accessibilité, performance, cohérence identitaire, et analyse régulière du site.
- Elles doivent être **réellement cochables dans l'application** (cases à cocher fonctionnelles, sélection conservée localement), et pas seulement écrites dans un document Markdown.
- Les suggestions retenues doivent être consignées dans `DOCUMENTATION_TOTALE.md` (règle 149), `DOCUMENTATION_SUIVI_AGENT.md`, `MEMOIRE_CONVERSATIONS.md` et `data/agent_suivi.json` sans jamais réécrire l'historique append-only.
- Cette règle est capitale et permanente ; elle complète les règles 147, 148 et 149 et reste compatible avec le flux direct actif dès la seconde 0.
