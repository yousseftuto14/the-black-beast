# Mémoire vivante — The Black Beast

Fichier **append-only** : ne jamais tronquer, réécrire ou supprimer les entrées existantes.
Rôle : restaurer le contexte complet au démarrage de chaque nouvelle session (règle 45).
Ne jamais y stocker de secrets (token API, mot de passe, clé GitHub) : seulement les décisions, règles, actions et états.

---

## 2026-11-26 — Session 1 (reprise après nouvelle session)

### Contexte de départ
- Nouvelle session : aucun souvenir des échanges précédents, mais projet complet sur le disque.
- Projet : **The Black Beast — Clash Royale API**, version **1.5.6 / build 43**.
- Vérifications initiales : serveur local `http://127.0.0.1:5001` → HTTP 200 ; `/api/version` local et Render → 1.5.6 build 43 ; dossier de sauvegarde présent.

### Actions effectuées
- Ouvert le site `http://127.0.0.1:5001/mobile/` dans un seul onglet navigateur, focalisé (règle 18).
- Confirmé l'affichage en direct : bandeau calligraphié « Youssef The Black Beast est en maintenance », barre dorée de mise à jour 60 s, panneau « Nouveautés 1.5.6 », tableau de bord complet. Aucune erreur console.
- Ouvert le mode développeur avec l'accord explicite de Youssef : appareil déjà enregistré → ouverture silencieuse, pas de code ressaisi, jeton valable 20 h.
- Cliqué « Vérifier la synchronisation » → **Site v1.5.6 (build 43), Fichier v1.5.6 (build 43), État ✅ synchronisé**.

### Problèmes signalés par Youssef
1. Sur Android, la mise à jour en temps réel n'a pas eu lieu ; le téléphone ne semble plus connecté à l'APK.
2. Le site affiche **99 notifications** dans la cloche, mais le téléphone n'est pas à jour.
3. Règle rappelée : « toujours tout mettre à jour ».

### Diagnostic
- L'aperçu navigateur pointe sur le **serveur local** `127.0.0.1:5001`, alors que l'APK charge **Render** `https://the-black-beast.onrender.com/mobile/`. Ce sont deux copies distinctes : une modification locale n'atteint le téléphone qu'après déploiement.
- Render est en ligne (page `/mobile/` → HTTP 200) et sert bien v1.5.6 build 43.
- **Signal de mise à jour cassé** : `noticeId` est figé à `2026-11-26-v1.4.1` dans `data/notice_id.json` et `deploy_ready/data/notice_id.json`. Le rechargement automatique des APK (60 s) ne se déclenche que si `version` ou `noticeId` change. Tout changement sans bump de version (messages, nouveautés, notes) est donc invisible du téléphone.
- **Bug du badge « 99 »** : `showUpdateNotice()` dans `mobile/www/js/app.js` (ligne ~217) compte `developerNotes` + **tout** l'historique des versions, au lieu des seulement nouveautés non vues.

### Nouvelles règles demandées par Youssef
- Règle 45 : mise à jour complète au démarrage de chaque nouvelle session.
- Règle 46 : mémoire vivante des conversations dans un fichier append-only, grande capacité.
- Règle 47 : MD mise à jour en même temps que le code et la sauvegarde.
- Règle 48 : ne jamais casser la chaîne de mise à jour temps réel de l'APK ; incrémenter `noticeId` à chaque publication ; badge = nouveautés non vues seulement.
- Règle 49 : amélioration continue et rappel de l'essentiel à chaque réponse.

### Décisions / suivi
- Mode développeur ouvert avec accord, puis laissé ouvert pour le travail en cours.
- Un seul onglet navigateur maintenu ouvert et focalisé.

### À ne pas oublier
- Vérifier les deux serveurs (local et Render) à chaque session (règle 40), pas seulement le local.
- Le `noticeId` doit changer à chaque publication, sinon le téléphone reste sur l'ancien contenu.
- Le badge de la cloche ne doit jamais afficher 99 à cause de l'historique complet.
