# HÉBERGEMENT 24 h/24 — The Black Beast

## Pourquoi le lien actuel n'est pas permanent

Le lien `https://...trycloudflare.com` est un **tunnel temporaire** attaché à ton PC.
Il fonctionne très bien tant que le PC est allumé, mais il change à chaque redémarrage et s'arrête si le PC s'éteint.

Pour un lien **unique, partageable tous les jours, accessible même quand tu n'es pas en ligne**, il faut héberger le serveur Flask sur Internet. Les fichiers sont prêts :

- `Procfile` — commande de démarrage
- `Dockerfile` — image conteneur
- `.dockerignore`
- `render.yaml` — configuration Render
- `server_communaute.py` — respecte la variable `PORT` de l'hébergeur

---

## Option A (recommandée) — Render, gratuit

1. Créer un compte sur <https://render.com> (email + mot de passe).
2. Créer un dépôt GitHub et y déposer le projet (sans `.env`).
3. Sur Render : **New → Web Service** → connecter le dépôt.
   - Runtime : Python
   - Build command : `pip install -r requirements.txt`
   - Start command : `python server_communaute.py`
   - Health check : `/health`
4. Variables d'environnement dans le tableau de bord :
   - `CR_API_TOKEN` = ton token Supercell (le même que dans `.env`)
   - `CR_PUBLIC_SERVER_URL` = l'URL obtenue, par exemple `https://the-black-beast.onrender.com`
   - `CR_ADMIN_PASSWORD` = ton code `Liban1998$` (le fichier `admin_password.json` est exclu du dépôt public)
5. Lien définitif à envoyer sur WhatsApp :
   `https://the-black-beast.onrender.com/mobile/`

⚠️ Le **plan gratuit** met le service en veille après ~15 min d'inactivité : le premier clic du matin peut prendre quelques secondes. Pour un service jamais en veille, passer au plan payant (environ 7 $/mois).

⚠️ **Token Supercell** : les clés API sont limitées par IP. Sur un hébergeur, l'IP Change. Dans <https://developer.clashroyale.com>, modifier la clé pour autoriser la nouvelle IP (ou `0.0.0.0/0` si tu acceptes). Sinon l'analyse affichera une erreur 403.

---

## Option B — Cloudflare Tunnel nommé (PC toujours allumé)

Domaine requis + compte Cloudflare gratuit. Donne une URL **fixe** (`https://blackbeast.ton-domaine.com`) tant que le PC est allumé. Pas de mise en veille, mais dépend du PC et de l'électricité.

---

## Données (important)

La base `data/community.db` (chat, membres, grades, arènes) est un fichier local.
Sur un hébergeur avec système de fichiers éphémère, les données reviennent à zéro lors d'un redéploiement.
Pour une vraie persistance, il faut une base hébergée (Postgres/Supabase) ou un disque persistant payant. Dis-moi si tu veux que je fasse cette migration.

---

## APT — version finale

Le code de l'APK est prêt mais **il ne faut le compiler qu'à la fin**, comme convenu.

Avant la compilation finale, deux valeurs doivent contenir l'URL définitive :

1. `mobile/www/version.json` → `"serverUrl": "https://TON-URL/mobile/"` (ou la racine de l'hébergeur)
2. `mobile/android/app/src/main/java/com/youssef/clashintel/MainActivity.java` → valeur par défaut de `serverUrl` (ligne ~167) au lieu de `http://127.0.0.1:5001`

L'application lit aussi `/api/version` au démarrage : avec `CR_PUBLIC_SERVER_URL` réglé sur l'hébergeur, l'URL se met à jour toute seule.

Commande de compilation finale : `scripts\build_apk.ps1`.

---

## Ce dont j'ai besoin de ta part

Je peux préparer tout, mais je ne peux pas créer un compte à ta place (vérification email).
Dis-moi :
- si tu as déjà un compte **Render**, **Railway**, **Fly.io**, **Cloudflare** ou **PythonAnywhere** ;
- ou si tu veux que je te fasse un pas-à-pas pour en créer un.
