# Guide d'administration en temps réel — UCF Clash Royale

## 1. Comment tes amis se connectent

1. Tu lances le serveur sur le PC :

   ```bash
   python server_communaute.py
   ```

   Il écoute sur `http://0.0.0.0:5001`. Sur le même Wi-Fi, ton PC a par
   exemple l'adresse `http://192.168.10.243:5001` (affichée au démarrage).

2. Chaque ami installe l'APK, ouvre l'onglet **En ligne**, saisit un pseudo
   et appuie sur **Se connecter**.

3. L'application interroge le serveur toutes les **2,5 secondes** : le membre
   apparaît chez toi avec :
   - son heure de connexion,
   - son temps passé en ligne,
   - son temps d'absence depuis sa dernière connexion.

4. Dans l'APK, si l'URL du serveur n'est pas la bonne, va dans
   **À propos → Paramètres → Serveur communauté** et mets l'IP du PC ou
   l'URL publique de ton serveur hébergé.

> Un ami n'est donc **pas** connecté automatiquement à l'installation :
> il doit choisir un pseudo et appuyer sur « Se connecter ».

## 2. Qui est administrateur

Par défaut, seuls ces pseudos sont administrateurs (`data/admins.json`) :

- `Youssef`
- `The Black Beast`
- `Tito14`
- `youuseftuto14`
- `yousefnetcom`

Tous les autres sont de simples membres : ils peuvent discuter et envoyer
photos / vidéos / notes vocales, mais **ne peuvent rien modifier**.
Le serveur vérifie le pseudo et renvoie `403 Interdit` pour toute action
administrative d'un autre membre.

## 3. Ce que tu peux faire en direct

Dans l'onglet **En ligne**, le panneau **🛡️ ADMINISTRATION** apparaît
uniquement pour toi. Sélectionne un membre dans la liste, puis :

| Bouton | Effet |
|---|---|
| **Mute 1h** | Le membre ne peut plus envoyer de messages pendant 1 heure |
| **Unmute** | Lève le mute |
| **Ban** | Le membre est déconnecté et ne peut plus se reconnecter |
| **Unban** | Lève le bannissement |
| **Promouvoir** | Donne les droits admin à un membre (pour t'aider) |
| **Rétrograder** | Retire les droits admin |

Tu peux aussi modifier `data/admins.json` directement sur le serveur.

## 4. Mode maintenance (façon Clash Royale)

1. Coche **Mode maintenance**.
2. Message par défaut : `Youssef Tito14 est en maintenance pour le logiciel.`
   (tu peux le changer dans le champ).
3. Appuie sur **Appliquer**.

Effet immédiat :

- Un **bandeau doré** s'affiche chez **tous** les utilisateurs en moins de
  10 secondes (leur application interroge `/api/maintenance` toutes les 10 s).
- **Le chat reste ouvert** : les membres peuvent continuer à discuter.
- Tu peux mener ta maintenance (modification du code, nouvelle version) pendant
  que la communauté reste connectée.
- Décoche la case et réapplique pour terminer.

## 5. Modifier l'application et publier une version

```bash
# 1. Activer la maintenance depuis l'application (ou en ligne de commande)
python -c "import requests; requests.post('http://127.0.0.1:5001/api/maintenance', json={'admin':'Youssef','maintenance':True,'message':'Mise à jour en cours'})"

# 2. Modifier le code puis incrémenter version.json ET build.gradle
#    (version + build, versionCode + versionName)

# 3. Régénérer les données intégrées
python scripts/export_real_profile.py "#QGRJ0CY"
python scripts/export_mobile_data.py
python scripts/download_card_icons.py

# 4. Recompiler
build_apk.bat                 # -> ClashIntelligence-v1.1.0.apk
desktop\build_exe.bat         # -> dist\UCFClashRoyale.exe

# 5. Distribuer le nouvel APK, puis désactiver la maintenance
python -c "import requests; requests.post('http://127.0.0.1:5001/api/maintenance', json={'admin':'Youssef','maintenance':False})"
```

Le fichier `PLAN_DE_TRAVAIL.md` décrit la feuille de route v1.1 → v3.

## 6. Pour être accessible depuis Internet

Le serveur Flask de `server_communaute.py` fonctionne sur n'importe quel
hébergeur Python (Render, Railway, VPS). Une fois déployé, indique l'URL
publique dans **À propos → Paramètres → Serveur communauté** de chaque APK.

> Pour la sécurité, utilise un mot de passe ou un reverse-proxy (HTTPS) avant
> une exposition publique. Le token Clash Royale reste sur le serveur :
> les applications ne le stockent pas (le proxy `/api/cr/...` s'en charge).
