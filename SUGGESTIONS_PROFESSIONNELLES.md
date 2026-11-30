# Suggestions professionnelles - etat courant (29 novembre 2026)

Source de verite : `00_PILOTAGE/VERSIONS_CENTRALES.json`. Aucune suggestion n'est imposee : elles sont presentees via le formulaire interactif reellement cochable (`question`, `multiple: true`) conforme a la regle capitale 258. Youssef coche lui-meme.

| Suggestion | Retenue par Youssef | Etat |
|---|---|---|
| Rotation du PAT GitHub | Oui (non prioritaire) | Action externe a faire par Youssef sur GitHub ; jamais affiche ni stocke ici |
| Cle privee GPG pour signature APK | Oui (non prioritaire) | En attente de la cle fournie par Youssef ; aucune signature inventee |
| Surveiller github.io/beast/ | Oui | Applique : ajout des controles `beast/version.json` et `beast/index.html` dans `controle_hebdo.ps1` |
| Test Android reel b117 | Oui | A faire par Youssef sur le telephone ; procedure dans le rapport de deploiement |
| Patch GPG / rotation non prioritaires | Oui | Enregistre comme actions externes non prioritaires ; aucun jeton ni cle manipule par l'agent |
| Guide de publication sur github.io | Oui | Publie : `guide-publication.html` (regle 258 ajoutee) |
| Rapport dans « A propos » | Oui | Publie : `rapport-deploiement.html`, lie depuis `cv.html` et `the-golden-beast.html` |
| Controle quotidien automatique | Oui | Actif : `aut_2281387c00011kwfTrOpG5ajzE`, tous les jours, tz Asia/Beirut |
| Checklist avant publication | Oui | Integree au guide publie + `CHECKLIST_AVANT_PUBLICATION.md` local |
| Verification SHA-256 native | Deja actif | taille + empreinte avant installation |
| Mode hors ligne / sans Render | Deja actif | aucun appel Render, maintenance desactivee |

Les versions b107, b108, b113, b114, b115 et b116 restent conservees et installables.


## Site dédié The Golden Beast — GitHub Pages (30 novembre 2026)

- Le site de l'application The Golden Beast est désormais un espace GitHub Pages séparé : `https://yousseftuto14.github.io/the-golden-beast-site/`, dépôt `the-golden-beast-site`.
- Il est généré par `02_THE_GOLDEN_BEAST/site/build-site-beast.mjs` depuis `00_PILOTAGE/VERSIONS_CENTRALES.json` : aucune valeur en dur, aucune dépendance Render, aucun backend.
- Le site principal `yousseftuto14.github.io` garde sa fiche et ses téléchargements ; l'option 2 de mise à jour dans l'APK passe toujours par le site principal, puis GitHub.
- La source de vérité des versions/liens reste le manifeste central ; toute modification doit régénérer les deux sites.
