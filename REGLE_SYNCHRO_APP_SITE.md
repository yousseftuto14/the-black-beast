# Règle de synchronisation application ↔ site (29 novembre 2026)

## Principe

Une seule source de vérité : `00_PILOTAGE/VERSIONS_CENTRALES.json`. Aucune version, aucun nom, aucun lien de téléchargement, aucune empreinte ne doit être saisi en dur dans le site ou dans les docs de suivi.

## Procédure obligatoire à chaque modification d'application

1. Mettre à jour le manifeste central (version, build, tag, nom de fichier, URL, SHA-256, taille).
2. Répercuter dans la source de l'application : `version.json`, `notice_id.json`, `build.gradle`/`pubspec.yaml`, code de mise à jour, `data/last_apk_build.json`, puis compiler et signer.
3. Exécuter `npm run generate` puis `npm run check` dans `02_THE_GOLDEN_BEAST/source` (code de sortie 0 obligatoire).
4. Exécuter `node build-site-v2.mjs` et `node build-readme.mjs` dans `03_SITE_GITHUB`.
5. Vérifier par grep/glob qu'il ne reste aucune ancienne version, aucun ancien nom et aucun lien Render dans : code, site, README, docs de suivi.
6. Prévisualiser le rendu (`site-v2-apercu.png`, navigateur/Microsoft Edge), puis publier.release GitHub et pages du site.
7. Consigner l'action (append-only) dans `DOCUMENTATION_TOTALE.md`, `DOCUMENTATION_SUIVI_AGENT.md`, `MEMOIRE_CONVERSATIONS.md` et `data/agent_suivi.json`.
8. Vérifier sur téléphone et dans Edge que l'APK, la release et le site affichent exactement la même version.

## Contrats par application

- **The Golden Beast** : release GitHub avec asset `.apk` obligatoire ; `fetchVersionManifest()` ignore une release sans asset ; vérification native taille + SHA-256 ; aucun appel Render.
- **The Golden Clean** : release `.apk` + `.apk.asc` + clé publique, empreinte GPG `DE5E0B8823480D26ED4573B877432C7527C78345`.
- **Nettoyeur PC Réel** : release `.exe` + `.asc` + clé publique, whitelist HTTPS et SHA-256 dans `updater.py`.

## Interdictions

- Ne jamais supprimer les releases `v2.2.22-b107` et `v2.2.23-b108`.
- Ne jamais écrire de PAT/jeton dans un fichier ni l'afficher ; uniquement `GITHUB_TOKEN`/`GH_TOKEN` en variable d'environnement.
- Ne jamais inventer de signature GPG : publier sans `.asc` si aucune clé privée n'est fournie, en s'appuyant sur le SHA-256 vérifié.
- Ne jamais réécrire l'historique append-only.


## Option 2 de mise à jour : site d'abord, GitHub ensuite (29 novembre 2026, v2.3.4-b115)

- Dans l'APK, l'option 2 (« Via mon site github.io ») ouvre **toujours** `https://yousseftuto14.github.io/golden-beast-downloads.html` via `siteDownloadsUrl()` (valeur lue dans `version.json`, avec repli codé dans `app.js`). La page du site contient le lien de téléchargement direct et le lien vers la release GitHub : les membres passent par le site, puis accèdent à GitHub si nécessaire.
- L'option 1 (« Installation en direct ») reste 100 % interne : `startDirectUpdate()` télécharge l'APK via `AndroidBridge.downloadUpdate`, affiche un pourcentage 0 → 100 %, vérifie taille + SHA-256, demande l'autorisation « sources inconnues », puis lance `installUpdate()`. **Aucun repli automatique vers un site ou GitHub sur erreur** : un message invite à utiliser l'option 2.
- `checkVersion()` ne modifie jamais la version installée : elle compare `installedVersion`/`installedBuild` (lus depuis le natif) au manifeste de la dernière release.

## Chaîne fiable après chaque déploiement

Un seul script de contrôle : `00_PILOTAGE/outils/verifier-chaine.ps1`. Il vérifie, dans l'ordre : le manifeste central, l'APK local (SHA-256 + taille), `version.json`, `notice_id.json`, `build.gradle`, `app.js`, `data.js`, la page `golden-beast-downloads.html` générée, puis (si le réseau est disponible) l'asset de la release GitHub et le `version.json` distant. Il doit afficher `VERIFIER_CHAINE_OK`.

Ordre de déploiement obligatoire : manifeste central → sources + build APK signé → `npm run generate` + `npm run check` (code 0) → `node build-site-v2.mjs` + `node build-readme.mjs` → publication de la release avec asset APK → push des fichiers source → publication des pages du site → `verifier-chaine.ps1` → consignation append-only.


## Regle capitale 258 - suggestions reellement cochables (29 novembre 2026)

- Les suggestions en fin de tache sont presentees avec le formulaire interactif `question` (`multiple: true`) : cases reellement cochables par Youssef, selection multiple, aucune case imposee.
- Les cases Markdown `[ ]` ne sont plus utilisees comme seul support de selection : elles ne sont pas cliquables dans l'application.
- Les choix retenus sont appliques immadiatement quand ils sont techniques, ou enregistres comme actions externes quand ils dependent de Youssef (PAT, cle GPG, test Android reEL).
- Consignation append-only dans les 6 documents de suivi + 2 `data/agent_suivi.json`.

## Surveillance de l'application live github.io/beast/ (choice Youssef 29/11)

- Le controle quotidien `00_PILOTAGE/outils/controle_hebdo.ps1` verifie desormais :
  - `https://yousseftuto14.github.io/beast/version.json` : version, build, `maintenance: false`, SHA-256 ;
  - `https://yousseftuto14.github.io/beast/index.html` : redirection vers `golden-beast-downloads.html` et identite `The Golden Beast`.
- Toute divergence (version figee, message de maintenance, ancien nom) est un echec du controle.


## Site dédié The Golden Beast — GitHub Pages (30 novembre 2026)

- Le site de l'application The Golden Beast est désormais un espace GitHub Pages séparé : `https://yousseftuto14.github.io/the-golden-beast-site/`, dépôt `the-golden-beast-site`.
- Il est généré par `02_THE_GOLDEN_BEAST/site/build-site-beast.mjs` depuis `00_PILOTAGE/VERSIONS_CENTRALES.json` : aucune valeur en dur, aucune dépendance Render, aucun backend.
- Le site principal `yousseftuto14.github.io` garde sa fiche et ses téléchargements ; l'option 2 de mise à jour dans l'APK passe toujours par le site principal, puis GitHub.
- La source de vérité des versions/liens reste le manifeste central ; toute modification doit régénérer les deux sites.
