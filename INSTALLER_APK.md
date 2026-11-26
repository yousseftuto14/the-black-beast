# Installer Clash Royale API (APK v1.1.0)

Fichier à installer : **`ClashIntelligence-v1.1.0.apk`** (27,9 Mo).
L'ancien fichier v1.0.0 (qui affichait « Page Web non disponible») a été supprimé.

## Sur ton émulateur (Boomo Player / BlueStacks / LDPlayer / Nox)

1. Ouvre l'émulateur.
2. **Glisse-dépose** le fichier `ClashIntelligence-v1.1.0.apk` dans la fenêtre de l'émulateur,
   ou utilise le bouton **« Installer un APK »** de l'émulateur et sélectionne le fichier.
3. Attends la fin de l'installation.
4. Une icône **The Black Beast** (couronne dorée) apparaît dans le lanceur de l'émulateur.
5. **Ouvre cette icône** : l'application s'ouvre en plein écran, comme une vraie app.

> Ne double-clique pas sur `index.html` : ce n'est pas comme ça qu'on installe l'application.

## Sur ton téléphone Android

1. Copie l'APK sur le téléphone (câble USB, Google Drive, WhatsApp…).
2. Ouvre le fichier avec le gestionnaire de fichiers.
3. Autorise l'installation d'applications « sources inconnues » si demandé.
4. Installe puis ouvre **The Black Beast** depuis l'écran d'accueil.

## Nom et URL de l'application

- Nom affiché : **The Black Beast**
- Ligne de produit / URL : **Clash Royale API**
- Lien profond (deep link) : `clashroyaleapi://royale` — ouvrir cette URL ouvre directement l'application.

## Connexion des amis

1. Lance le serveur communauté sur le PC : `python server_communaute.py` (port 5001).
2. Dans l'application, onglet **À propos → Paramètres → Serveur communauté** :
   - même Wi-Fi : `http://192.168.10.243:5001` (IP locale du PC) ;
   - sur Internet : l'URL publique de ton serveur hébergé.
3. Chaque ami ouvre l'onglet **En ligne**, saisit un pseudo et tape **Se connecter**.
4. Tu les vois apparaître chez toi avec leur heure de connexion et leur temps d'absence.

## Mode maintenance (comme Clash Royale)

Toi seul (administrateur) peux l'activer dans **En ligne → Administration** :
le bandeau « Youssef Tito14 est en maintenance pour le logiciel » s'affiche chez tout le monde,
**mais le chat reste ouvert**.
