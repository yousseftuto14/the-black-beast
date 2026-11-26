# À quoi servent les deux paramètres de l'application ?

Dans l'onglet **À propos → Paramètres**, tu trouves deux champs. Voici leur rôle exact.

---

## 1. Serveur communauté

**Format :** `http://adresse:5001` (par défaut `http://127.0.0.1:5001`)

C'est l'adresse du serveur que tu lances avec :

```bash
python server_communaute.py
```

Il fournit **quatre choses** à l'application :

| Fonction | Ce que ça fait |
|---|---|
| **Présence** | Affiche les membres connectés, leur heure de connexion, leur temps en ligne et leur temps d'absence |
| **Messagerie** | Messages texte, photos, vidéos et notes vocales entre toi et tes amis |
| **Maintenance** | Active le bandeau « Youssef Tito14 est en maintenance… » chez tout le monde, sans couper le chat |
| **Proxy API** | Récupère les cartes, le profil et le battlelog depuis l'API Clash Royale **sans exposer le token dans l'APK** |

**Quand le modifier ?**
- Sur le même PC que le serveur : laisse `http://127.0.0.1:5001`.
- Depuis ton émulateur (Boomo Player) : mets l'IP locale du PC, par exemple `http://192.168.10.243:5001` (elle est affichée quand tu lances le serveur).
- Depuis Internet ou un autre téléphone : mets l'URL publique de ton serveur hébergé.

**Si l'adresse est mauvaise :** l'onglet « En ligne » affiche « Hors ligne » et le mode « En ligne » de l'analyse ne peut pas récupérer tes données. Le mode démo, lui, continue de fonctionner.

---

## 2. Token API Clash Royale

Le token est la **clé secrète** créée sur https://developer.clashroyale.com.

- Il est enregistré dans le fichier **`.env`** sur le PC qui héberge le serveur (`CR_API_TOKEN=...`).
- Il sert à interroger l'API officielle : `/cards`, `/players/{tag}`, `/battlelog`.
- **Il ne doit jamais être mis dans l'APK** : c'est le serveur qui le détient et qui répond via `/api/cr/...`.

Le champ « Token API » de l'application permet une utilisation avancée (appel direct depuis l'appareil). **Laisse-le vide dans la plupart des cas** : le proxy du serveur s'en charge.

**Erreurs possibles :**
| Code | Signification |
|---|---|
| `401` | Token invalide ou expiré |
| `403` | IP non autorisée sur le portail développeur (ajoute l'IP du serveur) |
| `404` | Tag joueur introuvable |
| `429` | Limite de requêtes atteinte (réessaie plus tard) |

---

## 3. Mode démo vs mode en ligne

- **Mode démo** : l'application utilise le snapshot de ton compte enregistré dans `data/live_snapshot.json` (14 000 trophées, roi 16, 30 combats). Fonctionne sans réseau.
- **Mode en ligne** : l'application demande au serveur les données **fraîches** de l'API officielle pour le tag saisi. Nécessite le serveur communauté allumé, le bon token et la bonne IP autorisée.

Le tag accepte `#QGRJ0CY` ou `QGRJ0CY` : le `#` est ajouté automatiquement.

---

## 4. Tournois : ce que fait et ne fait pas l'application

L'application **ne crée pas** de tournoi dans Clash Royale. L'API officielle de
Supercell expose uniquement la consultation (`GET /v1/tournaments/{tag}`) :
il n'existe **aucun endpoint de création**.

Procédure réelle :

1. Dans **Clash Royale** → onglet **Tournois** → **Créer un tournoi** (gratuit,
   0 gemme). Donne-lui un nom libre, par exemple « The Black Beast ».
2. Le jeu affiche un **vrai tag** (ex. `#ABC123`). Copie-le.
3. Dans l'application → **Tournois → Publier un tournoi**, colle ce tag réel
   et publie l'annonce.
4. Tes amis voient l'annonce, copient le tag et le collent dans
   **Clash Royale → Tournois → Rejoindre** avec le mot de passe si tu en as mis un.

Le bouton **WhatsApp** envoie uniquement un petit message avec ce tag et la
marche à suivre — jamais le code du projet ni une génération de QR. Le bouton
**Copier le tag court** copie seulement `#ABC123`.

Le tag `#TBBEAST` affiché par défaut est un **exemple suggéré** : il ne fonctionnera
que si tu crées réellement un tournoi dans le jeu et que tu utilises ce tag.
