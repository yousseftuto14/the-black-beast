# Manuel de reprise — The Black Beast

Ce document permet de continuer le projet **sans assistant IA**, de façon structurée et sûre.
Il complète `DOCUMENTATION_TOTALE.md` (les 70 règles) et `MEMOIRE_CONVERSATIONS.md` (l'historique du travail).

## 1. Où est le projet

- **Source unique** : `C:\Users\youssef\Desktop\dossier complet github\02_THE_GOLDEN_BEAST\source`
- **Copie de déploiement** : `...\deploy_ready` (contient son propre `.git`)
- **Sauvegarde** : `C:\Users\youssef\Desktop\The Black Beast - SAUVEGARDE`
- **Dépôt** : `https://github.com/yousseftuto14/the-black-beast.git` (privé)
- **Site public** : `https://yousseftuto14.github.io/beast/index.html`
- **Site local** : `http://127.0.0.1:5001/mobile/`
- **Console admin** : `http://127.0.0.1:5001/admin/`
- **Tableau de travail** : `http://127.0.0.1:5001/mobile/travail.html`

## 2. Mémoire du projet (à lire en premier)

| Fichier | Rôle |
|---|---|
| `DOCUMENTATION_TOTALE.md` | Toutes les règles permanentes (1 à 70). Lire en entier. |
| `MEMOIRE_CONVERSATIONS.md` | Journal daté de tout le travail depuis le début. Append-only : ne jamais effacer. |
| `MANUEL_REPRISE.md` | Ce document : procédures et commandes. |

## 3. Procédure à chaque modification (ordre strict)

1. Modifier le code dans la **source**.
2. Incrémenter version/build/`noticeId` :
   ```powershell
   python scripts\publish_release.py 1.8.8 "Note 1" "Note 2"
   ```
   (Le script met aussi `developer_notes.json` avec les **seules** notes neuves et ajoute l'entrée dans `update_history.json`.)
3. Tester :
   ```powershell
   python -m pytest -q
   node --check mobile\www\js\app.js
   python -m py_compile src\online\online_app.py scripts\publish_release.py
   ```
   Attendu : **39 tests passés**.
4. Redémarrer le serveur local si le code Python a changé :
   ```powershell
   Stop-Process -Id (Get-NetTCPConnection -LocalPort 5001 -State Listen).OwningProcess -Force
   Start-Process python -ArgumentList server_communaute.py -WorkingDirectory "C:\Users\youssef\Desktop\dossier complet github\02_THE_GOLDEN_BEAST\source" -WindowStyle Hidden
   ```
5. Synchroniser les fichiers modifiés vers `deploy_ready`.
6. Déployer :
   ```powershell
   git -C deploy_ready add -A
   git -C deploy_ready commit -m "vX.Y.Z - description"
   git -C deploy_ready push origin main
   ```
7. Vérifier que local et Render renvoient la même version :
   ```powershell
   curl.exe -s http://127.0.0.1:5001/api/version
   curl.exe -s https://api.github.com/repos/yousseftuto14/the-black-beast/releases/latest
   ```
8. **Une seule** sauvegarde, à la toute fin :
   ```powershell
   robocopy "C:\Users\youssef\Desktop\dossier complet github\02_THE_GOLDEN_BEAST\source" "C:\Users\youssef\Desktop\The Black Beast - SAUVEGARDE" /MIR
   ```
   Ne jamais la faire deux fois, ne jamais copier un fichier à la main dans la sauvegarde.
9. Écrire l'entrée dans `MEMOIRE_CONVERSATIONS.md` et vérifier la MD.

## 4. Vérification complète (début et fin de chaque session)

- [ ] Lire `DOCUMENTATION_TOTALE.md` et `MEMOIRE_CONVERSATIONS.md`
- [ ] Comparer version / build / `noticeId` : `version.json`, `/api/version` local, `/api/version` Render
- [ ] `/api/live/status` → `synced: true`
- [ ] `git -C deploy_ready status --short` → vide, dernier commit poussé
- [ ] 39 tests, `node --check`, `py_compile`
- [ ] Service worker à la bonne version ; `app.js` contient le poll 60 s et le contrôle au retour d'onglet
- [ ] `robocopy /L` (lecture seule) : source = sauvegarde
- [ ] Pages ouvertes sans erreur console
- [ ] Notes membres filtrées et non répétitives

## 5. Points importants

- **Sécurité** : le token API Clash Royale reste uniquement dans `.env` et sur Render. Jamais dans l'APK ni dans un dépôt public. Mot de passe admin : `Liban1998$` (développeur uniquement).
- **Comptes membres** : pseudo + mot de passe haché PBKDF2 côté serveur, sessions 30 jours (`data/community.db`).
- **APK** : charge l'URL distante, se met à jour tout seul toutes les 60 s. Ne recompiler que sur demande (scripts `build_apk.ps1`).
- **Deck** : 8 cartes, maximum 2 évolutions, 2 héros, 3 cartes spéciales (règles officielles mars 2026).
- **AMR League** : résultats saisis dans le mode développeur, stockés dans `data/amr_league.json`, diffusés en temps réel.
- **Sons** : musique d'ambiance (3 ambiances), son de mise à jour, son de fin de mise à jour avec vibration, alerte developpeur à la connexion.
- **Format des notes publiques** : clair, professionnel, centré sur l'utilisateur ; jamais de détails internes (IA, code, terminal, fichiers, secrets).

## 6. En cas de problème

| Symptôme | Action |
|---|---|
| Le téléphone affiche une ancienne version | Vérifier `noticeId` ; rafraîchir ; contrôler le service worker |
| Render affiche une ancienne version | Attendre le déploiement GitHub, revérifier `/api/version` |
| `/api/member/me` renvoie 401 | Session expirée : se reconnecter |
| Tests qui échouent sur le chat | Vérifier que les tests créent un compte via `auth_headers()` |
| Serveur local injoignable | Redémarrer `server_communaute.py` (voir §3.4) |
| Sauvegarde différente de la source | Un seul `robocopy /MIR` depuis la source, à la fin |

## 7. Identité visuelle

Marque exacte **The Black Beast**, bleu ciel clair + calligraphie or foncé, noms de cartes en français.
Interface propre, dispositions soignées, jamais de chevauchement, jamais de carte coupée.

---

Document créé pour garantir la continuité du projet même sans agent IA.

## CORRECTIF 29 novembre 2026 - suppression totale de Render

Les URLs `the-black-beast.onrender.com` mentionnees ci-dessus sont historiques et
ne doivent plus etre utilisees. The Golden Beast 2.3.2 (build 113) est une
application native autonome : l'interface est embarquee dans l'APK, la mise a
jour est verifiee sur les GitHub Releases avec verification SHA-256, et le
site de reference est https://yousseftuto14.github.io/the-golden-beast.html .
Aucun serveur externe n'est requis au demarrage ni pour les mises a jour.
