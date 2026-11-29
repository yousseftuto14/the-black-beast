# Checklist avant publication — The Golden Beast

A executer dans cet ordre, a chaque modification suivie d'un deploiement.

- [ ] `00_PILOTAGE/VERSIONS_CENTRALES.json` mis a jour en premier (version, build, tag, APK, SHA-256, taille)
- [ ] Version propagee dans `mobile/www/version.json`, `js/app.js`, `js/data.js`, `build.gradle`, `data/notice_id.json`
- [ ] `npm run generate` puis `npm run check` -> code 0
- [ ] APK signe recompile (`scripts/build_apk.ps1`) ; SHA-256 et taille renotes apres build
- [ ] `deploy_ready` resynchronise et commit localement (jamais de git add/commit dans `source`)
- [ ] Release GitHub publiee avec un asset APK verifie (digest distal == SHA-256 local)
- [ ] Fichiers source pousses via la session Edge/CDP authentifiee (un seul onglet)
- [ ] Site regenere (`build-site-v2.mjs`, `build-readme.mjs`) puis pages publiees sur github.io
- [ ] Option 1 (installation directe 0-100 %) et option 2 (site puis GitHub) verifiees dans l'APK
- [ ] `verifier-chaine.ps1` -> `VERIFIER_CHAINE_OK`
- [ ] Consignation append-only dans les 6 documents de suivi et les 2 `agent_suivi.json`
- [ ] Aucun PAT dans les fichiers ; b107, b108, b114, b115 conserves

En cas d'echec : ne pas publier. Corriger la source, puis reprendre a la premiere etape.
