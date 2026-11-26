# REPRISE DE SESSION — The Black Beast

Date de cette sauvegarde : **26 novembre 2026**

Ce fichier contient tout ce qu'il faut pour continuer le projet dans une nouvelle session sans rien perdre.

---

## CODE PERSONNEL — CONFIDENTIEL

**`Liban1998$`**

- C'est le mot de passe de la console d'administration `/admin/`.
- Il est enregistré dans `data/admin_password.json`.
- Il est valable pour tout le travail présent et futur.
- Toute personne qui essaie d'entrer sans le bon code voit :
  **« Cet endroit est réservé aux développeurs. The Black Beast. »**
- Le serveur délivre un jeton de session (24 h) conservé dans le navigateur : pas besoin de retaper le code à chaque fois.
- Le bouton **Déconnexion** efface le jeton.

---

## ACCÈS EN LIGNE (téléphone, WiFi, 4G, étranger)

| Usage | URL |
|---|---|
| Application pour les membres (permanent) | `https://the-black-beast.onrender.com/mobile/` |
| Console administrateur | `https://the-black-beast.onrender.com/admin/` |
| Espace de travail privé (outil d'annotation) | `https://the-black-beast.onrender.com/mobile/?annotate=1` |
| Dépôt GitHub (code source) | `https://github.com/yousseftuto14/the-black-beast` |
| Aperçu local | `http://127.0.0.1:5001/mobile/` |

- L'URL Render est **permanente** : elle fonctionne 24 h/24, même quand le PC est éteint.
- Le plan gratuit met le service en veille après ~15 min sans visite (réveil en ~1 min au premier clic).
- Le déploiement se fait automatiquement à chaque `git push` sur `main`.
- Secrets sur Render : `CR_API_TOKEN`, `CR_ADMIN_PASSWORD`, `CR_PUBLIC_SERVER_URL`.
- ⚠️ La clé API Supercell est limitée à l'IP `194.246.88.51` : il faut autoriser l'IP de Render dans developer.clashroyale.com pour que l'analyse fonctionne en ligne.
- L'ancien tunnel Cloudflare (`...trycloudflare.com`) reste disponible localement mais n'est plus l'URL de référence.
- Pour relancer le serveur local : `python server_communaute.py` (port 5001).

---

## IDENTITÉ ET RÈGLES

- Nom de marque **exact** : **The Black Beast**.
- Design : bleu ciel clair, calligraphie or foncé.
- Tag analysé : `#QGRJ0CY`.
- Données réelles de l'API Supercell, noms de cartes **en français** partout.
- Un seul champ de tag pour l'analyse, pas de bascule démo/live, repli sur snapshot local si le serveur est indisponible.
- Comparateur de deux joueurs côte à côte.
- Les membres n'entrent que leur **pseudo**, jamais de token.
- Le token API reste dans `.env`, jamais dans l'APK. Le champ token de l'interface est non modifiable et affiche `The Black Beast` au clic.

Contacts : WhatsApp `+961 71 291 856` · TikTok `@youuseftuto14` · YouTube `@yousefnetcom`.

---

## GRADES ET PERMISSIONS RÉELLES

| Niveau | Grade | Droits |
|---|---|---|
| 0 | Membre | Chat, médias, tournois, Finder (masqué), analyse, Guide. Ne modifie rien. |
| 1 | Chef I | Badge, accueil, signalement prioritaire. Aucune modification. |
| 2 | Chef II | Épingler un message, mute/unmute (1 h), valider un résultat d'arène. |
| 3 | Chef III | Archiver un message, épingler un tournoi. |
| 4 | Chef IV | Ban/débannir, expulser. Jamais le code, les réglages ni l'administrateur. |
| 5 | Administrateur (toi) | Contrôle total : grades, maintenance, interface, serveur, token. |

- Promotion / rétrogradation **uniquement** depuis `/admin/` → **Membres & Staff** → **Promotion manuelle** → pseudo + grade → **Appliquer le grade**.
- Rétrograder = grade `0` (Membre).
- Seuils serveur : mute = 2, archive / épingler tournoi = 3, ban / kick = 4, promotion = 5, Finder = 5.
- Explication visible dans l'app : **À propos → GRADES & RÔLES**.

---

## FONCTIONNALITÉS DÉJÀ LIVRÉES

- Analyse réelle (profil `BoA<c3>ThęBėãst`, 14 000 trophées, tour 16, arène `Spirit Square`, clan `【BØĂ】★◇241◆☆`, 123 cartes, 30 batailles).
- Générateur de decks avec quotas de rôles, justifications par carte, notes de compétences, stratégie, variantes ÉVO/HERO, tri et filtres.
- Affichage des 30 batailles avec 8 icônes de cartes chacune, alignement propre.
- Chat communautaire, salons, médias (photos, vidéos, fichiers, vocaux), sondages, messages épinglés.
- Membres connectés en temps réel et listed.
- Tournois communautaires + **« Tournoi spécial Blackbeast »** (ex-Finder mondial, réservé à toi, classé par pays/langue).
- **Arènes 1v1 / 2v2** : création par les membres, 8 places, arbre qualifications → quarts → demis → finale, 👑 couronne et applaudissements synthétisés au vainqueur. Validation des résultats : Chef II+.
- Bandeau de maintenance avec point vert clignotant et message calligraphié.
- **Verrouillage total** : écran fermé « Youssef The Black Beast est en maintenance », aucune action possible.
- Maintenance automatique pendant tes sessions privées `?annotate=1`, désactivation après 5 minutes sans activité.
- Outil d'annotation privé : sélection à la souris, rapport copié dans le presse-papiers.
- Console admin `/admin/` : vue d'ensemble, membres & staff, messages, tournois, maintenance, réglages d'interface, devtools.
- Protection par mot de passe sur toutes les routes `/api/admin/`.

---

## FICHIERS CLÉS

| Fichier | Rôle |
|---|---|
| `src/online/online_app.py` | Backend Flask : endpoints, rôles, permissions, arènes, Finder, maintenance, admin |
| `mobile/www/index.html` | Interface principale, écrans, section rôles, arènes, verrouillage |
| `mobile/www/css/app.css` | Design, bandeau maintenance, écran fermé, arènes |
| `mobile/www/js/app.js` | Logique : analyse, comparateur, tournois, arènes, chat, maintenance |
| `mobile/www/js/engine.js` | Analyse et génération de decks côté navigateur |
| `mobile/www/js/admin.js` | Console admin : login, jeton, maintenance |
| `mobile/www/admin/index.html` | Interface de la console admin |
| `mobile/www/member.html` | Aperçu membre |
| `src/models/french_names.py` | Noms de cartes en français |
| `src/models/schemas.py` | Normalisation des payloads API |
| `src/builder/deck_generator.py` | Générateur Python et explications |
| `src/analysis/deck_analyzer.py` | Audit de decks |
| `data/admin_password.json` | Ton code personnel |
| `data/public_url.json` | URL publique du tunnel |
| `.env` | Token API (ne pas le diffuser, ne pas le mettre dans l'APK) |

---

## COMMANDES UTILES

```powershell
python -m pytest                              # 39 tests passent
node --check mobile/www/js/app.js             # vérifier la syntaxe JS
node --check mobile/www/js/admin.js           # vérifier la syntaxe JS admin
python server_communaute.py                   # lancer le serveur (port 5001)
```

Compilation **finale uniquement sur demande explicite** :
- `scripts\build_apk.ps1` → APK
- `desktop\build_exe.bat` → EXE Windows

---

## DIAGNOSTIC — erreur 400 quand on rejoint une arène

- Le créateur d'une arène est inscrit **automatiquement à la place 1**.
- Cliquer « Rejoindre » avec le pseudo du créateur renvoie 400 : *« Vous avez créé cette arène : vous êtes déjà inscrit à la place 1. »* — le créateur doit cliquer sur **Voir l'arbre**.
- Un **autre pseudo** fonctionne et prend la place suivante (vérifié : place 2).
- Arène complète à 8 joueurs → *« Tournoi complet (8 places) »*.
- L'interface affiche maintenant le **vrai message du serveur** au lieu du générique « Serveur HTTP 400 ».
- Le champ pseudo est rempli avec le pseudo du chat ; s'il est vide, message : *« Entrez un pseudo avant de rejoindre. »*

## ÉTAT AU MOMENT DE LA SAUVEGARDE

- **39 tests passent.**
- Aucune recompilation APK/EXE effectuée pendant l'itération ; tu veux attendre la version finale.
- `ClashIntelligence-v1.1.0.apk` et `dist\ClashRoyaleAPI.exe` existent mais sont **périmés** par rapport aux derniers changements d'interface.
- Serveur et tunnel en cours d'exécution au moment de cette sauvegarde.
- Maintenance active avec le message calligraphié.

---

## RÈGLES DE TRAVAIL À RESPECTER

1. À chaque modification, ouvrir / focaliser l'aperçu dans le navigateur pour que tu voies l'interface.
2. Ne jamais recompiler l'APK ou l'EXE sans que tu le demandes.
3. Ne jamais mettre le token API dans l'APK.
4. Préserver exactement la marque **The Black Beast** et le design bleu ciel / or foncé.
5. Les membres ne voient ni l'annotation, ni le menu admin, ni le Finder / Tournoi spécial Blackbeast.
6. **Rafraîchir la sauvegarde après chaque modification** dans `C:\Users\youssef\Desktop\The Black Beast - SAUVEGARDE\` (même dossier à chaque fois).
7. Toujours travailler dans le même dossier, sur le même Bureau et le même ordinateur.

---

## SAUVEGARDE — DOSSIER FIXE

Toujours le **même** dossier, sans date, pour pouvoir le copier telle quelle sur une clé USB :

`C:\Users\youssef\Desktop\The Black Beast - SAUVEGARDE\`

- Ce dossier est **rafraîchi après chaque modification** du projet.
- Il contient une copie complète : code, interface, `.env`, `data/`, `build/`, `dist/`, APK, tests, docs et ce fichier `REPRISE_DE_SESSION.md`.
- Procédure USB : copier le dossier entier sur la clé, sans le renommer. En cas de panne du PC, recopier le dossier sur le Bureau d'un autre ordinateur et l'ouvrir comme dossier de travail.
- Le projet de travail reste **toujours** `C:\Users\youssef\Desktop\youssef clash royal api`, sur le même Bureau et le même ordinateur.
