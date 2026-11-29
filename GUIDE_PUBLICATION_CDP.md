# Guide de publication reutilisable (Edge CDP 9223)

Ce guide decrit la procedure exacte pour publier The Golden Beast : APK natif, GitHub Releases, code source GitHub et site `yousseftuto14.github.io`. Il remplace les multiples essais scripts par un enchainement unique et verifiable.

## Regle des onglets

- **Un seul onglet par defaut.** `03_SITE_GITHUB/cdp6.mjs` se connecte au premier onglet `github.com` ou a celui dont l'URL contient `cmd.match` ; l'action `replacefile2` navigue elle-meme vers la page d'edition, puis vers le blob apres commit. Il n'est donc pas necessaire d'ouvrir un onglet par fichier.
- N'ouvrir un second onglet que si une verification doit rester affichee pendant qu'une edition se deroule dans le premier (par exemple garder la page de release ouverte tout en poussant des fichiers). Toujours dire pourquoi.
- Les scripts historiques (`push-pages-final.mjs`, `push-source-beast*.ps1`, `cdp-nav.mjs`) ouvrant un onglet par fichier restent disponibles mais ne sont plus la methode recommandee.
- Si plusieurs onglets GitHub sont deja ouverts, les fermer (CDP `http://127.0.0.1:9223/json/close/<id>`) ou utiliser un `match` unique et zero-pade.

## Prerequis

1. Microsoft Edge lance avec `--remote-debugging-port=9223` et le profil GitHub authentifie (`http://127.0.0.1:9223/json/version` doit repondre).
2. Verifier la session : `node 00_PILOTAGE/outils/cdp-eval.mjs <match> @00_PILOTAGE/outils/expr-url.js` ; la page doit afficher le tableau de bord `youssesftuto14` sans bouton `Follow`.
3. Ecrire `03_SITE_GITHUB/cdp-command6.json` **sans BOM** :
   `[IO.File]::WriteAllText($p, $json, [Text.UTF8Encoding]::new($false))`. Un BOM casse `JSON.parse` de `cdp6.mjs`.
4. Ne jamais afficher ni ecrire de PAT : la session Edge authentifiee suffit.

## Procedure

### 1. Manifeste central (source de verite unique)

Modifier `00_PILOTAGE/VERSIONS_CENTRALES.json` : version, build, tag, nom de l'APK, URL de release, `apk_sha256`, `apk_taille`, `precedente_installable`, `site_telechargements`. Ne jamais supprimer les versions conservees.

### 2. Sources, build et validation locale

```powershell
cd "02_THE_GOLDEN_BEAST\source"
powershell -ExecutionPolicy Bypass -File scripts\build_apk.ps1
# reporter taille + SHA-256 dans VERSIONS_CENTRALES.json et mobile/www/version.json
powershell -ExecutionPolicy Bypass -File "..\..\00_PILOTAGE\outils\sync_deploy_ready.ps1"
cd deploy_ready
git add -A; git commit -m "Release vX.Y.Z-bN"
cd ..
npm run generate
npm run check        # doit retourner 0 / RESULTAT: SAIN
```

**Important** : ne jamais lancer `git add`/`git commit` dans `source` ; uniquement dans `source\deploy_ready`.

### 3. Site

```powershell
cd "03_SITE_GITHUB"
node build-site-v2.mjs
node build-readme.mjs
```

Les pages sont generatees depuis le manifeste (`VERSIONS_CENTRALES.json`) : plus aucun fetch distant dans `build-readme.mjs`.

### 4. Publication de la release GitHub (un seul onglet)

1. Naviguer dans l'onglet unique vers `https://github.com/yousseftuto14/the-black-beast/releases/new?tag=<TAG>`.
2. Remplir titre, corps (taille, SHA-256, versions conservees, lien site) puis cliquer `Publish release` (`expr-publish-only*.js`).
3. L'UI GitHub refuse l'extension `.apk` : copier l'APK vers `$env:LOCALAPPDATA\Temp\opencode\<NOM>.zip`, puis avec `cdp-upload-asset*.mjs`, installer un listener `change` sur `#releases-upload` qui redéfinit `File.name` en `.apk` et `File.type` en `application/vnd.android.package-archive`, et utiliser `DOM.setFileInputFiles` avec le `.zip`.
4. Attendre que l'aria-label indique `1 file selected: <NOM>.apk` (l'upload peut prendre plus de 2 minutes), puis cliquer `Update release` (`expr-save-release.js`).
5. Verifier : `verifier-chaine.ps1` (API GitHub publique) ou, si le quota est epuise, la page release et `raw.githubusercontent.com` avec un cache-buster.

### 5. Push du code source et des pages du site (meme onglet)

- Code source : action `replacefile2` de `cdp6.mjs`, repo `the-black-beast`, avec `path` = fichier local, `message` et `description`. Verifier apres coup avec `check-source-diff.mjs` (API contents base64 + repli raw) que tous les fichiers sont `SAME`.
- Site : memes actions pour le repo `yousseftuto14.github.io`. Mapping canonique : `site-home-v2.html` -> `index.html`, `site-cv-v2.html` -> `cv.html`, `site-the-golden-beast.html` -> `the-golden-beast.html`, `site-golden-beast-downloads.html` -> `golden-beast-downloads.html`, `site-sitemap-v2.xml` -> `sitemap.xml`. Verifier avec `check-site-diff.mjs`.
- Un bouton `Commit changes` desactive signifie generalement que le contenu distant est deja identique : le verifier avant de considecer echec.

### 6. Verification de la chaine

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "00_PILOTAGE\outils\verifier-chaine.ps1"
powershell -NoProfile -ExecutionPolicy Bypass -File "00_PILOTAGE\outils\controle_hebdo.ps1"
```

`verifier-chaine.ps1` controle manifeste -> APK local (SHA-256 + taille) -> version.json/notice_id/build.gradle/app.js/data.js -> page site generee -> release GitHub + version.json distant. `controle_hebdo.ps1` ajoute les pages live (`golden-beast-downloads.html`, `cv.html`, `the-golden-beast.html`), la page release live et l'asset APK en HEAD. Les deux doivent afficher `..._OK`.

### 7. Consignation append-only

Ajouter une section datee dans les 6 documents (`DOCUMENTATION_TOTALE.md`, `DOCUMENTATION_SUIVI_AGENT.md`, `MEMOIRE_CONVERSATIONS.md` dans `00_PILOTAGE` et `02_THE_GOLDEN_BEAST/source`) et un objet dans les 2 `data/agent_suivi.json`, puis pousser ces 4 fichiers via `replacefile2`. Toujours laisser une ligne vide avant le nouveau titre `##`. Ne jamais reecrire l'historique.

## Depannage

- `We don't support that file type.` : extension `.apk` refusee par l'UI ; utiliser le contournement `.zip` + override `File.name`.
- `API rate limit exceeded` : utiliser `raw.githubusercontent.com` avec cache-buster ou la page release ; ne pas insister sur l'API.
- Texte illisible dans PowerShell 5 : les fichiers UTF-8 sans BOM sont lus en ANSI ; utiliser `[IO.File]::ReadAllText($p, [Text.Encoding]::UTF8)` ou Ecrire les scripts en ASCII.
- `git add -A` dans `source` : annuler avec `git rm --cached -r -f .` ; ne jamais committer depuis `source`.
- Signature GPG : ne jamais inventer de `.asc` ; sans cle privee fournie, s'appuyer sur le SHA-256 natif et documenter l'attente.
