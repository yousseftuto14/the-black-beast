# GUIDE PAS-À-PAS — mettre The Black Beast en ligne gratuitement

Durée : environ 20 minutes. Aucune carte bancaire nécessaire.

On va faire : **Ton PC → GitHub → Render → lien permanent**.

Le fichier `A_DEPLOYER.zip` (30 Mo), dans ce dossier, contient déjà exactement les bons fichiers. Il **ne contient pas** ton token `.env`, ni les dossiers `build/`, `dist/`, ni l'APK.

---

## ÉTAPE 1 — Créer un compte GitHub

1. Ouvre <https://github.com/signup> dans ton navigateur.
2. Entre ton adresse email, un mot de passe, un nom d'utilisateur.
3. Résous le petit test, puis **Create account**.
4. Ouvre ton email et clique sur le lien de vérification.

---

## ÉTAPE 2 — Créer le dépôt (le "dossier" en ligne)

1. Va sur <https://github.com/new>.
2. **Repository name** : `the-black-beast`
3. Choisis **Public** (nécessaire pour le plan gratuit de Render).
4. **Ne coche rien** d'autre : pas de README, pas de .gitignore, pas de licence.
5. Clique **Create repository**.

---

## ÉTAPE 3 — Déposer les fichiers

1. Sur ton Bureau, ouvre `C:\Users\youssef\Desktop\youssef clash royal api`.
2. Fais un clic droit sur **`A_DEPLOYER.zip`** → **Extraire tout** → choisis un dossier sur le Bureau, par exemple `the-black-beast`.
3. Sur la page GitHub de ton dépôt (vide), clique **uploading an existing file**.
4. Sélectionne **tous les fichiers et dossiers extraits** et glisse-les dans la fenêtre.
5. En bas, dans **Commit changes**, laisse le texte par défaut et clique **Commit changes**.

⚠️ Vérifie que le fichier `.env` n'est **pas** présent sur GitHub. S'il y est, supprime-le immédiatement.

---

## ÉTAPE 4 — Autoriser la nouvelle IP sur ton token Supercell

Le token Clash Royale est protégé par IP. Sur l'hébergeur, l'IP change.

1. Va sur <https://developer.clashroyale.com> et connecte-toi.
2. Ouvre **My API Keys** → ta clé → **Modify**.
3. Dans **Allowed IPs**, ajoute l'IP de l'hébergeur, ou `0.0.0.0/0` pour autoriser partout.
4. Enregistre.

Sans cette étape, l'analyse affichera une erreur **403** en ligne.

---

## ÉTAPE 5 — Créer le compte Render

1. Va sur <https://render.com/register>.
2. Inscris-toi avec **GitHub** (le plus simple) ou avec ton email.
3. Vérifie ton email si besoin.

---

## ÉTAPE 6 — Créer le service web

1. Sur Render, clique **New +** → **Web Service**.
2. Connecte ton dépôt `the-black-beast` → **Connect**.
3. Remplis exactement :

| Champ | Valeur |
|---|---|
| Name | `the-black-beast` |
| Region | Frankfurt |
| Branch | `main` |
| Runtime | `Python 3` |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `gunicorn "wsgi:app" --bind 0.0.0.0:$PORT` |
| Plan | **Free** |

4. Clique **Create Web Service**.
5. Attends la fin du déploiement (quelques minutes). La barre doit passer au vert **Live**.

---

## ÉTAPE 7 — Ajouter les variables secrètes

Dans l'onglet **Environment** du service :

| Clé | Valeur |
|---|---|
| `CR_API_TOKEN` | Ton token Supercell (le même que dans ton `.env`) |
| `CR_PUBLIC_SERVER_URL` | L'URL que Render t'a donnée, par exemple `https://the-black-beast.onrender.com` |

Clique **Save Changes**. Render redémarre automatiquement.

---

## ÉTAPE 8 — Vérifier et récupérer le lien

1. Ouvre `https://the-black-beast.onrender.com/health` → tu dois voir `{"ok":true,"service":"community"}`.
2. Ouvre `https://the-black-beast.onrender.com/mobile/` → l'application s'affiche.
3. C'est ce lien que tu envoies sur WhatsApp :

**https://the-black-beast.onrender.com/mobile/**

Le lien `/admin/` reste protégé par ton code `Liban1998$`.

---

## Limites du plan gratuit (à connaître)

- Le service se met en **veille après 15 minutes sans visite**. Le premier clic de la journée prend environ **1 minute** avant de s'ouvrir. Ensuite tout est normal.
- La base de données `community.db` est un fichier local : elle est **réinitialisée à chaque redéploiement**. Le chat, les grades et les arènes repartent de zéro. Pour une persistance réelle, il faudra une base hébergée — dis-moi et je m'en occupe.
- Bandeau : 5 Go/mois. Largement suffisant pour quelques dizaines de membres.
- Pour **zéro veille**, il faut passer au plan payant (environ 7 $/mois) ou utiliser Coolify sur un serveur à toi.

---

## Alternative 100 % open source (plus tard)

Coolify (licence Apache 2.0) s'installe sur un VPS ou un PC toujours allumé. Le logiciel est gratuit, tu paies seulement la machine (environ 5-10 €/mois chez un hébergeur VPS), ou rien si tu utilises ton propre ordinateur. Le `Dockerfile` fourni fonctionne directement avec Coolify. Avantage : URL fixe, base persistante, aucune mise en veille.

---

## Quand tu voudras compiler l'APK

Ne le fais pas maintenant. Le jour de la version finale :

1. Remplace `"serverUrl"` dans `mobile/www/version.json` par ton URL Render.
2. Remplace la valeur par défaut `http://127.0.0.1:5001` dans `MainActivity.java` (ligne ~167) par la même URL.
3. Lance `scripts\build_apk.ps1`.

Je m'en occupe avec toi quand tu me le demanderas.
