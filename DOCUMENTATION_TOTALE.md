# DOCUMENTATION TOTALE — The Black Beast

Document unique regroupant tous les fichiers Markdown du projet. Chaque section garde le nom du fichier original et son contenu intégral.

> **Version courante : 2.2.24 (build 109).**
> Règle : à chaque modification ou amélioration, incrémenter le numéro de build dans `mobile/www/version.json`, et la version mineure quand la modification est importante. Mettre à jour aussi les autres déclarations de version (backend, application Windows, Android, données mobiles).
> 
> ⚠️ Divergence préalable corrigée : l'état réel du projet (code, version.json, Render, build.gradle) est en 2.1.6/build 84. L'annonce précédente de 2.1.12/build 94 ne correspondait pas à des modifications code effectives — cette divergence a été consignée dans le cahier des charges (CAHIER_DES_CHARGES.md) et corrigée ici pour refléter l'état réel.
> Règle : à chaque modification ou amélioration, incrémenter le numéro de build dans `mobile/www/version.json`, et la version mineure quand la modification est importante. Mettre à jour aussi les autres déclarations de version (backend, application Windows, Android, données mobiles).

## ⚠️ PETITS DÉTAILS À TOUJOURS RESPECTER (mémoire du projet)

1. **Sauvegarde** : après CHAQUE modification, robocopy `/MIR` vers `C:\Users\youssef\Desktop\The Black Beast - SAUVEGARDE` — toujours le même dossier, prêt pour clé USB.
2. **Aperçu** : garder **une seule page ouverte**, la focaliser après chaque changement pour que l'utilisateur voie le résultat en temps réel.
3. **Déploiement** : JAMAIS sans son accord explicite. Il veut d'abord l'APK installé sur son téléphone, puis il dira « déploie ».
4. **APK** : ne recompiler que sur demande (sauf changement d'assets/version nécessitant une nouvelle compilation). L'APK charge l'URL distante et se met à jour tout seul toutes les 60 s.
5. **Version** : incrémenter build/version à chaque changement, partout (version.json, app.js, data.js, backend, desktop, scripts, Android, ce document).
6. **Identité** : nom affiché « **The Golden Beast** » (titre, bannières, écrans, maintenance) avec dégradé doré animé or profond → or lumineux, contour net et reflet continu. Les identifiants techniques (paths de sauvegarde `The Black Beast - SAUVEGARDE`, URL Render `the-black-beast`, clés `cr_*`, nom de clé API, pseudo admin, `Liban1998$`, `.env`) restent inchangés. Noms de cartes en français.
7. **Sécurité** : token API uniquement dans `.env` et sur Render, jamais dans l'APK ni dans un dépôt public. Champ token non éditable → clic affiche « The Black Beast ». Code admin `Liban1998$` réservé au développeur.
8. **Membres** : pseudo seulement, jamais de token. Un seul champ de tag. Aucune statistique personnelle affichée par défaut (anonymisation).
9. **Grades** : 0 membre, 1-4 chefs, 5 administrateur. Promotion/rétrogradation uniquement par l'admin. Seuils : mute 2, archive/épingle 3, ban/kick 4, promotion 5, Finder 5.
10. **Maintenance** : bandeau calligraphié + point vert, verrouillage total en option, auto pendant le travail avec extinction après 10/15/20/30 min d'inactivité.
11. **Notifications** : permanentes, cumulatives, badge rouge avec le nombre de messages à l'intérieur. Seul le développeur peut effacer.
12. **Accès développeur** : bouton visible seulement pour l'admin. Les autres doivent demander ; l'admin reçoit une notification et autorise ou refuse. Les invités ne peuvent modifier que les messages de clan/discussion — jamais les sources, le site ou les réglages sensibles.
13. **Présence animée** : vert connecté, rouge déconnecté, orange inactif dans l'app, violet en discussion.
14. **Tournois** : suppression instantanée par le créateur ou l'admin ; le tournoi d'exemple épinglé ne doit jamais réapparaître après suppression.
15. **Stratégies** : chaque archétype doit expliquer comment attaquer, avec 8 decks variés et des noms de cartes.
16. **Tournoi spécial Blackbeast** réservé à l'admin ; classement par pays/langue ; pas de « Finder mondial » pour les membres.
17. **Hébergement** : Render plan gratuit, URL `https://the-black-beast.onrender.com/mobile/`, dépôt GitHub **privé**, gardien toutes les 10 min.
18. **Onglet de travail** : à chaque nouvelle tâche, fermer l'ancien onglet et ouvrir/focaliser le nouvel onglet en cours, pour que l'utilisateur voie le travail en temps réel. Une seule page ouverte à la fois.
19. **Estimation de maintenance** : à chaque travail ajouté, afficher à droite du bandeau « YOUSSEF THE BLACK BEAST est en maintenance » le temps estimé restant, mis à jour en direct.
20. **Jamais oublier un détail dit par l'utilisateur** : noter ici immédiatement toute nouvelle règle.
21. **Avertissement d'installation APK** : un APK installé hors Google Play affiche toujours un avertissement « fichier dangereux / source inconnue », même sain et signé avec une clé de release. Causes techniques à éliminer : clé de debug, permissions inutiles (caméra), trafic HTTP en clair. Utiliser une vraie clé de release, retirer les permissions inutiles, HTTPS uniquement. Pour supprimer complètement l'avertissement auprès du public, il faut publier sur le Google Play Store (compte développeur + signature Google + validation) — uniquement avec l'accord explicite de l'utilisateur.
22. **Maintenance et propriétaire** : en maintenance avec verrouillage total, le propriétaire (devRole « owner ») doit continuer à voir toute l'interface — seul le bandeau calligraphié et l'ETA s'affichent pour lui. L'écran « Application fermée » est réservé aux autres membres. Le rôle propriétaire est fourni par le serveur (`state.you.devRole`) et mémorisé localement (`cr_owner`) pour être appliqué dès le chargement.
23. **Suggestions proactives** : à chaque demande de l'utilisateur, répondre précisément ET proposer des suggestions / idées d'amélioration meilleures que ce qu'il a proposé. Noter ces suggestions dans la réponse, même brièvement, et les inscrire ici quand elles deviennent des règles permanentes.
24. **Accès développeur par code** : le mode développeur n'est accessible qu'après saisie du code `Liban1998$`, validé côté serveur (`/api/dev/unlock`) qui renvoie un jeton temporaire (24 h) transmis dans l'en-tête `X-Admin-Token`. Le pseudo seul ne suffit jamais. Bouton « 🔒 Mode développeur » visible de tous, mais panneau fermé sans code ; « quitter » efface le jeton.
25. **Promotion** : seul l'administrateur peut promouvoir ; grade maximum **Chef IV (niveau 4)**, jamais Administrateur (5). La rétrogradation retire **un seul grade** à la fois (4→3→2→1→0). Aucun membre ne peut promouvoir qui que ce soit.
26. **Espace développeur** : panneau structuré en cartes numérotées, tout en français, espacement généreux, bouton « Console admin complète » principal et bien visible. Réglages utiles : copier le lien de la console, ouvrir le site public, recharger, texte agrandi, nouvel onglet, raccourci Ctrl+Maj+D, durée de session restante.
27. **Appareil développeur** : le bouton développeur est invisible pour les autres. Enregistrement unique au moyen du code (validé par `/api/dev/unlock`, qui renvoie un identifiant d'appareil). Ensuite `/api/dev/auto` ouvre la session silencieusement sur cet appareil uniquement, sans demander le code. Premier enregistrement : cinq appuis rapides sur le badge de version. Les autres ne voient aucun bouton et ne peuvent pas saisir le code.
28. **Sessions console persistantes** : les jetons admin sont sauvegardés dans `data/admin_tokens.json` et rechargés au démarrage, pour que la console ne déconnecte pas l'utilisateur à chaque redémarrage du serveur.
29. **Mises à jour automatiques par l'assistant** : l'utilisateur ne publie rien lui-même. À chaque modification, l'assistant incrémente la version et le build partout (via `scripts/publish_release.py`), écrit les notes de version dans `mobile/www/version.json` et ajoute l'entrée à l'historique. Tous les APK installés interrogent `/api/version` toutes les 60 s, détectent le changement et rechargent l'interface automatiquement — aucune réinstallation, aucune action demandée à l'utilisateur.
30. **Séparation ordinateur / téléphone** : le site, la console admin et les raccourcis clavier (Ctrl+Maj+D, nouvel onglet) restent sur ordinateur ; l'APK mobile garde ses propres commandes tactiles (cinq appuis sur le badge de version). Les textes et réglages propres à chaque plateforme sont masqués sur l'autre (`desktop-only` / `mobile-only`).
31. **Maintenance uniquement développeur** : aucun bouton de maintenance chez les membres ni dans le panneau admin ordinaire. Tout est dans le mode développeur. Maintenance automatique : elle s'allume dès que le développeur est actif et s'éteint après 5 minutes (réglable 5/10/15/20/30) sans activité ; elle se réactive à son retour.
32. **Autorisations des chefs** : le développeur accorde individuellement, dans son mode développeur, le droit d'envoyer un fichier et/ou une note vocale aux chefs (niveaux 1 à 4). Par défaut tout est refusé. Les boutons correspondants sont masqués chez les membres et le serveur refuse l'envoi sans autorisation. Les membres voient une interface propre, sans configuration.
33. **Sujet personnel — avertissement APK** : ne jamais afficher dans les notifications de mise à jour ni dans les « Nouveautés » des membres tout ce qui concerne l'avertissement d'installation Android, la signature, le Play Store ou les virus. Ces sujets restent strictement entre l'utilisateur et l'assistant. Le serveur filtre ces mots dans `_public_notes()` avant toute diffusion.
34. **Déploiement continu** : l'utilisateur a autorisé le déploiement automatique après chaque modification. À chaque changement : incrémenter la version via `scripts/publish_release.py`, tester, sauvegarder, synchroniser `deploy_ready`, pousser sur GitHub et vérifier que `https://the-black-beast.onrender.com/api/version` renvoie la nouvelle version. Aucune action demandée à l'utilisateur, aucun APK à réinstaller.
35. **Expérience de mise à jour** : quand une nouvelle version ou un nouveau `noticeId` est détecté, afficher une barre de progression dorée de 60 secondes avec compte à rebours, puis recharger automatiquement sans bouton manuel. Pendant une maintenance avec verrouillage, afficher une bannière calligraphique animée et garder uniquement la messagerie accessible (les autres écrans sont masqués).
36. **Résumé obligatoire après chaque modification dans le terminal** : à chaque fois que l'assistant modifie le projet, il doit terminer par un petit résumé clair indiquant (1) ce qui a été changé, (2) si le travail est bien fait et vérifié (tests, aperçu), (3) si la sauvegarde `robocopy` vers `C:\Users\youssef\Desktop\The Black Beast - SAUVEGARDE` a bien été faite, (4) la version déployée. Ce résumé est exigé même pour les toutes petites modifications.
37. **iPhone** : un iPhone n'installe ni APK ni DMG/ISO. Il faut un **IPA signé** via l'App Store/TestFlight, impossible sans compte développeur Apple (99 USD/an), certificats et macOS/Xcode. La copie iPhone immédiate est une **PWA** : `manifest.webmanifest`, `sw.js`, icônes et balises `apple-mobile-web-app-*`. L'utilisateur ouvre le lien dans Safari puis « Partager → Sur l'écran d'accueil ». Le lien se partage sur WhatsApp. Un vrai IPA pourra être préparé plus tard si l'utilisateur obtient le compte Apple.
38. **Fichiers à envoyer pour iPhone** : `INSTALLER_IPHONE_PWA.html` (carte autonome avec QR code intégré et lien cliquable) et `INSTALLER_IPHONE_PWA.txt` (lien + étapes) sont dans la racine du projet. L'utilisateur peut les copier et les envoyer sur WhatsApp ; le destinataire ouvre le lien dans Safari et ajoute l'application à l'écran d'accueil.
39. **Installation Android par QR code** : l'APK est hébergé à `/download/app.apk` (copie dans `deploy_ready/downloads/app.apk`). La page `/mobile/install/` affiche les deux QR codes (Android et iPhone) ; un accès rapide « Installer » est sur l'accueil. Le QR Android pointe vers le téléchargement direct de l'APK.
40. **Synchronisation des versions** : après chaque modification, vérifier que la même version est renvoyée partout : `mobile/www/version.json`, `http://127.0.0.1:5001/api/version`, `https://the-black-beast.onrender.com/api/version`, APK et `deploy_ready`. Le service worker doit utiliser le réseau en priorité pour `/api/version`, `version.json` et l'accueil, avec un nom de cache changé à chaque version par `scripts/publish_release.py`. Si un appareil affiche une ancienne version, c'est un cache du service worker : un rechargement corrige.
41. **Thèmes personnels** : dans « À propos », cinq thèmes (ciel, nuit, bleu, rouge, vert) sont disponibles gratuitement pour tous les membres. Le choix est stocké dans `localStorage` (`cr_theme`) et s'applique uniquement sur l'appareil du membre, jamais chez les autres.
42. **Suivi du travail en temps réel — développeur uniquement** : dans le mode développeur, la section « État du travail » affiche la version du site, celle du fichier, le dernier changement et un bouton « Vérifier la synchronisation ». Ces informations ne sont accessibles qu'au propriétaire.
43. **Anti-cache strict** : le service worker utilise le réseau en priorité pour **toutes** les requêtes du site (API, HTML, JS, CSS, version.json, images). Le cache ne sert que hors ligne. Cela évite qu'un téléphone ou un PC affiche une ancienne version alors que Render est à jour.
44. **Rafraîchir le message des membres à chaque déploiement** : **avant** de pousser, mettre à jour `data/developer_notes.json` dans la racine et dans `deploy_ready/data/` avec le titre et la version courants (sinon le déploiement écrase le message publié par l'API), puis publier aussi via `POST /api/developer/notes` avec le jeton de `/api/dev/unlock`. Ne jamais laisser l'ancien message en place : c'est la cause des « Nouveautés » périmées vues sur téléphone. Vérifier ensuite que `/api/version` renvoie le bon titre de note.

45. **Reprise complète au début de CHAQUE nouvelle session — avant tout travail** : quand une session commence à se remplir et qu'une nouvelle session est ouverte, l'assistant doit, AVANT de commencer toute tâche, revérifier intégralement l'état du projet : (1) lire `DOCUMENTATION_TOTALE.md` en entier et `MEMOIRE_CONVERSATIONS.md` ; (2) vérifier tous les fichiers et dossiers (source, `data/`, `deploy_ready/`, `mobile/`, `desktop/`, `src/`, `scripts/`, `tests/`, sauvegarde) ; (3) vérifier que tout est connecté en ligne : serveur local `127.0.0.1:5001`, site public `the-black-beast.onrender.com`, `/api/version` des deux, état du dépôt `deploy_ready` (git propre) ; (4) vérifier que tout est synchronisé avec les sites et les applications (version, build, `noticeId`, notes du jour, APK servi) ; (5) afficher un rapport d'état complet à Youssef ; (6) seulement ensuite continuer le travail en cours. Ne jamais sauter cette étape, ne jamais travailler avant d'avoir vérifié. La mémoire conversationnelle n'est pas conservée d'une session à l'autre : la MD et le fichier mémoire sont la seule mémoire durable.

46. **Mémoire vivante des conversations** : toutes les conversations, décisions et règles importantes sont enregistrées dans `MEMOIRE_CONVERSATIONS.md` à la racine, sous forme d'entrées datées. Ce fichier est **append-only** : ne jamais tronquer, réécrire ou remplacer les entrées précédentes, afin de garder une grande capacité de stockage et de servir de tampon de mémoire entre les sessions. Ne jamais y stocker de secrets (token API, mot de passe, clé GitHub) : uniquement les décisions, règles, résumés d'actions et états. À chaque nouvelle session, lire ce fichier avant de répondre.

47. **MD, code et sauvegarde synchronisés** : à chaque modification, mettre à jour `DOCUMENTATION_TOTALE.md` en même temps que le code et la sauvegarde `robocopy /MIR` (règle 1), et ajouter l'entrée correspondante dans `MEMOIRE_CONVERSATIONS.md`. Ordre : modifier le code → incrémenter la version (`scripts/publish_release.py`) → mettre à jour la MD → écrire la mémoire → sauvegarder → synchroniser `deploy_ready` → tester → déployer. Aucune étape ne doit être oubliée, même pour une petite modification.

48. **Chaîne de mise à jour temps réel de l'APK — ne jamais la casser** : l'APK charge `https://the-black-beast.onrender.com/mobile/`, tandis que l'aperçu du navigateur pointe sur `http://127.0.0.1:5001/mobile/`. Ce sont deux copies distinctes : toute modification doit être déployée avant d'apparaître sur le téléphone. Le rechargement automatique des APK (60 s) ne se déclenche que si `version` **ou** `noticeId` change. Il faut donc incrémenter `noticeId` à chaque publication **et** à chaque changement de message ou de nouveautés (sans changement de version), sinon l'APK reste sur l'ancien contenu sans le signaler. Le badge rouge de la cloche ne doit compter que les nouveautés non vues, jamais tout l'historique des versions (bug du « 99 »). Vérifier après chaque déploiement que `/api/version` renvoie la nouvelle version et le nouveau `noticeId`.

49. **Amélioration continue et rappel de l'essentiel** : l'assistant doit toujours chercher à faire mieux, anticiper les problèmes de synchronisation et rappeler spontanément ce qui est important pour Youssef (sauvegarde, version, déploiement, APK, sécurité, anonymisation). Toute nouvelle règle donnée à l'oral est inscrite immédiatement dans `DOCUMENTATION_TOTALE.md` et dans `MEMOIRE_CONVERSATIONS.md` (règle 20), sans attendre qu'on la redemande.

50. **Une seule sauvegarde, structurée et ordonnée** : à chaque lot de modifications, faire **exactement UNE** sauvegarde `robocopy /MIR` vers `C:\Users\youssef\Desktop\The Black Beast - SAUVEGARDE`, à la toute fin, quand tous les fichiers sont stabilisés. Ne jamais la faire deux fois, ne jamais copier des fichiers à la main dans la sauvegarde en plus, ne jamais fusionner ou mélanger des fichiers n'importe comment. Source et sauvegarde doivent avoir exactement la même arborescence, propre et ordonnée. Si une correction est nécessaire après la sauvegarde, corriger d'abord dans la source, puis refaire UNE seule sauvegarde finale — pas de copie parasite.

51. **Organisation canonique des dossiers** : la source (`C:\Users\youssef\Desktop\youssef clash royal api`) est l'unique référence. Arborescence : `src/` (serveur), `mobile/` (site, APK, Android), `desktop/` (application Windows), `data/` (données vivantes), `scripts/` (outils), `tests/`, `deploy_ready/` (copie de déploiement avec son `.git`), `downloads/` (APK servi), `sorties/` (rapports générés), `archives/` (anciens builds et bundles périmés). Les fichiers de service (`main.py`, `wsgi.py`, `requirements.txt`, `Dockerfile`, `render.yaml`, `Procfile`, `DOCUMENTATION_TOTALE.md`, `MEMOIRE_CONVERSATIONS.md`) restent à la racine. La sauvegarde est le miroir exact de cette source via `robocopy /MIR` — aucune structure parallèle, aucun doublon manuel.

52. **Messages aux membres — filtre professionnel** : les notes diffusées aux membres (`developerNotes`, notes de version) doivent rester simples et professionnelles. Ne jamais y révéler : l'usage d'une intelligence artificielle ou d'un assistant, le terminal, le serveur local, les sessions de travail, les noms de fichiers/scripts, le code source, les secrets, les tokens, les clés, GitHub, ni ce que Youssef modifie en interne. Montrer uniquement des informations basiques et utiles : ce qui a été amélioré pour eux, en langage clair. Le serveur applique un filtre de sécurité sur les notes avant diffusion ; la console développeur reste privée. Les détails de travail restent dans la MD et la mémoire, jamais chez les membres.

53. **Page de travail en temps réel — toujours ouverte à côté** : à chaque fois qu'on travaille ensemble, y compris dans toutes les sessions futures, l'assistant ouvre et garde à côté de la conversation la petite page `http://127.0.0.1:5001/mobile/travail.html` (« Travail en direct »), qui affiche en continu la version, le build, le `noticeId`, la synchronisation local / site public, le dernier changement et la tâche en cours. Cette page se rafraîchit toute seule (toutes les 5 s). L'assistant met à jour `mobile/www/travail_live.json` au fur et à mesure du travail pour que Youssef voie ce qui se passe en direct. Exception à la règle 18 : le site principal reste ouvert ET cette petite page de suivi reste ouverte à côté, les deux focalisées selon le besoin. Mise à jour au millimètre près : toute valeur affichée doit correspondre exactement aux fichiers et aux serveurs.

54. **Petit son à chaque mise à jour** : la page « Travail en direct » émet un son bref et discret (« ting ») dès qu'une nouvelle version ou un nouveau `noticeId` est détecté, via Web Audio API, sans fichier audio externe. Le son s'active au premier clic sur la page (contrainte des navigateurs) et peut être coupé par le bouton. Aucun son lors d'un simple rafraîchissement sans changement.

55. **Sons dans l'application — pour tous les membres** : l'application embarque `js/sounds.js` (Web Audio API, aucun fichier audio, aucun téléchargement). (1) clic doux et agréable à chaque navigation (boutons, liens, accès rapide) ; (2) son « ting » montant à chaque nouvelle version ou nouveau `noticeId`, pour que tous les membres installés entendent la mise à jour ; (3) musique d'ambiance calme et **variée à l'infini**, légèrement médiévale dans l'esprit Clash Royale : sept tonalités différentes (Do majeur, La mineur, Fa majeur, Sol mixolydien, Mi mineur, Si bémol, Ré dorien) et six motifs mélodiques se succèdent, avec nappes et basse, tempo légèrement variable, volume très bas. **La musique est activée par défaut** et continue en arrière-plan sans limite de durée. Un bouton 🎵 **visible de tous les membres** dans l'en-tête ouvre un petit panneau de réglages : **musique marche/arrêt**, **sons des touches marche/arrêt**, **curseur de volume de 0 à 100 %** (gain master commun à tous les sons) et **choix de la langue**. Le panneau se ferme en cliquant n'importe où hors de lui (comme l'assistant), sans être obligé de toucher le ✕. Le choix est mémorisé dans `localStorage` (`cr_sound_prefs`) et s'applique immédiatement. Le son démarre après la première interaction (règle des navigateurs), sans paquet de notes au réveil. Rien de bruyant ni de gênant : douceur et professionnalisme avant tout.

56. **Analyse complète obligatoire à la fin de CHAQUE projet ou tâche** : aussitôt un travail terminé, refaire exactement la même analyse que celle du début de session (règle 45), sans attendre qu'on la demande : (1) comparer version, build et `noticeId` entre `mobile/www/version.json`, `/api/version` local et `/api/version` public ; (2) vérifier `/api/live/status` (`synced: true`) ; (3) vérifier que `deploy_ready` est propre (`git status`) et que le dernier commit est poussé ; (4) lancer `python -m pytest -q`, `node --check` et `python -m py_compile` ; (5) vérifier que le service worker porte la bonne version et que `app.js` contient le contrôle 60 s **et** le contrôle au retour sur l'onglet (membres déjà connectés) ; (6) vérifier en lecture seule que la source et la sauvegarde sont identiques (`robocopy /L`) — sans faire une seconde sauvegarde ; (7) vérifier les pages ouvertes et l'absence d'erreurs console ; (8) vérifier que les notes membres sont filtrées ; (9) écrire le résultat dans `MEMOIRE_CONVERSATIONS.md`. Si un point échoue, corriger, puis refaire l'analyse complète. Ne jamais déclarer un projet terminé sans cette analyse.

57. **Constructeur de deck et alerte de fin de mise à jour** : dans l'onglet Decks, le mode « Construire » ajoute les cartes choisies dans une **grille de 8 cases carrées** (4 × 2, style Clash Royale, clic sur une case pour retirer la carte). Chaque carte affiche son code (`CRD-/EVO-/HER-` + identifiant), son élixir, sa rareté et sa forme. Dès deux cartes, un panneau millimétré affiche les **synergies** (archétypes communs ou rôles complémentaires), un **score d'équilibre /100** avec grade, la **courbe d'élixir optimisée** (barres 1 à 8, légende légères/cœur/lourdes, moyenne cible 3,0-3,5 et explication automatique : manque de cartes à 1-2 élixir, excès de cartes lourdes, coût moyen trop élevé, etc.) et des conseils pour un équilibre parfait (win condition, sort, anti-air, cycle) — valable pour 2, 3, 4 cartes ou plus, en forme normale, évolution ou héros. Graphisme soigné, doré et bleu ciel, bien cadré. À part : une **alerte distincte de fin de mise à jour** émet 3 brefs signaux avec la même sonorité que l'application et fait vibrer le téléphone (`navigator.vibrate`). **La musique d'ambiance reste inchangée** : l'alerte ne la modifie jamais.

58. **Comptes membres officiels et changelog professionnel** : les membres se connectent avec un **pseudo et un mot de passe** ; les mots de passe sont hachés côté serveur (PBKDF2-SHA256, sel aléatoire, jamais stockés en clair) et les sessions durent 30 jours, une session active par compte. L'en-tête `X-Member-Token` accompagne les actions de messagerie ; le token n'est jamais exposé publiquement. La liste des membres connectés affiche **la date et l'heure de connexion** et la durée, visible par la communauté. Le filtre des notes membres (règle 52) est assoupli pour autoriser la mention fonctionnelle « mot de passe », mais interdit toujours secrets, tokens, IA, terminal, serveur local, sessions de travail, noms de fichiers et détails internes. Les notes publiées doivent **dire explicitement ce qui a changé**, avec un ton professionnel, clair et factuel : ce sont les seules informations que les membres reçoivent ; les détails de travail restent privés dans la MD et la mémoire.

59. **Option d'actualisation pour les membres** : un bouton **🔄** est visible dans l'en-tête pour tous les membres. Au clic, il vérifie immédiatement `/api/version` : si une nouvelle version ou un nouveau `noticeId` existe, il lance la barre de progression et le rechargement automatique ; sinon il rafraîchit la messagerie et la présence en direct et affiche « Tout est à jour ». Le bouton tourne pendant la vérification. Cela complète le contrôle automatique des 60 s et le contrôle au retour sur l'onglet (règle 48/56), pour que l'écran monte toujours en temps réel pendant une mise à jour.

60. **Assistant flottant (petit robot) — utilité et fermeture naturelle** : le bouton 🤖 en bas à droite ouvre un panneau soigné qui explique clairement son utilité (« À propos — ce que je peux faire pour vous ») et propose quatre accès rapides : Analyser, Decks, Tournois, À propos, en plus des commandes texte. Le panneau se ferme en cliquant **n'importe où dans la page** (hors du panneau), sans être obligé de cliquer sur le ✕. Le bouton ✕ reste disponible. Graphisme soigné, cohérent avec la marque.

61. **Mise à jour instantanée partout, à chaque modification** : dès que Youssef demande un changement, l'assistant le répercute dans le **même lot de travail** sur toutes les couches : source, `deploy_ready`, site local, site public Render, page « Travail en direct » et applications APK déjà installées (via incrément de `version` **et** `noticeId`, sans réinstallation). Aucune modification ne doit rester seulement locale. Vérifier immédiatement après le déploiement que `/api/version` local et public renvoient la même version et le même `noticeId`, que le tableau de bord affiche « Tout est synchronisé », et que les APK se rechargent seuls en moins de 60 s. Le bouton 🔄 et le contrôle au retour sur l'onglet offrent une actualisation immédiate supplémentaire.

62. **Tableau de bord de deck et horloge temps réel** : la grille du deck comporte toujours **8 cases carrées compactes** visibles sans défilement (position collante, 4 × 2), chaque carte affichant son numéro, son code, son **niveau jusqu'à 16** et son image entière. Le panneau d'analyse ajoute un **profil en polygone** (Attaque, Défense, Cycle, Anti-air, Synergie), les **forces et faiblesses**, la courbe d'élixir expliquée et optimisée (légères/cœur/lourdes), des conseils sur **quand jouer chaque carte** et les statistiques d'équilibre. Une **horloge en temps réel** est affichée dans l'en-tête du site (`#live-clock`, HH:MM:SS, date au survol), actualisée chaque seconde.

63. **En-tête propre — version et heure à gauche** : la version et l'heure sont regroupées dans une rangée `.topbar-meta` en haut à **gauche**, les commandes (🎵, 🔔, Mode développeur) à droite, et le titre « The Black Beast » centré **en dessous**, sans aucun chevauchement. Pastilles discrètes, fond crème translucide, pas de blanc opaque sur le titre. Vérifier visuellement après chaque modification de l'en-tête.

64. **Règles officielles Clash Royale pour les formes spéciales** (vérifié sur Supercell, mise à jour mars 2026) : un deck contient **8 cartes**, avec **1 emplacement Évolution, 1 Héros et 1 Wild** — soit au maximum **2 évolutions, 2 héros et 3 cartes spéciales au total**. Le constructeur refuse l'ajout d'une 3ᵉ évolution, d'un 3ᵉ héros ou d'une 4ᵉ carte spéciale, affiche des compteurs `Évolutions x/2`, `Héros x/2`, `Spéciaux x/3`, et un message clair. Ne jamais annoncer « 3 évolutions et 3 héros » : c'est faux.

65. **AMR League Royal dans les Arènes** : section dédiée avec règles professionnelles (duel 1v1, victoire 3 pts +1 si 3-0, défaite 0 pt +1 si un jeu gagné, différence de couronnes comptée), bouton « Je participe » et **tableau hiérarchique bleu** : barrages (10 → 8), quarts de finale, demi-finales, finale 👑. Le gagnant passe au tour suivant. Les inscriptions sont conservées sur l'appareil (`cr_amr_players`, 10 joueurs max). Intégrer toute nouvelle règle de compétition dans cette section.

66. **Notes de version sans répétition, historique complet et ton professionnel** : à chaque publication, `scripts/publish_release.py` réécrit `data/developer_notes.json` avec **uniquement les nouveautés de la version courante** et ajoute l'entrée à `data/update_history.json` sans doublon. Ne jamais recopier dans une version ce qui a déjà été annoncé. Les membres peuvent consulter tout l'historique du début à la fin via `updateHistory`. Le texte doit être **clair, agréable et professionnel** : expliquer ce qui change pour l'utilisateur, sans jamais parler du code source, des outils utilisés, du terminal, du serveur local, des sessions de travail, de secrets ou de détails internes (filtre serveur `_public_dev_notes`). Les détails techniques restent dans `DOCUMENTATION_TOTALE.md` et `MEMOIRE_CONVERSATIONS.md`.

67. **Présence temps réel, alertes développeur et affichage soigné** : la liste des membres se met à jour en continu (poll 2,5 s) ; à la fermeture de la page, un signal `POST /api/online/leave` marque la sortie immédiatement. **Uniquement pour le développeur** (`devRole: owner` ou admin), l'arrivée d'un nouveau membre déclenche un son distinct en deux « ting » et un message ; aucun son chez les membres. L'en-tête affiche à gauche version, heure, **date complète** et un **badge appareil** (icône + niveau de batterie quand disponible, 🎧 si des écouteurs sont détectés). La console admin s'ouvre en **thème gris clair** (plus de fond noir) avec un bouton pour basculer vers le thème sombre ; le choix est mémorisé (`cr_admin_theme`). Le développeur dispose d'outils temps réel : connexions, discussions et état du site.

68. **Avis, partage autorisé et sobriété des données** : une carte simple dans « À propos » permet 👍/👎 (compteurs serveur `data/ratings.json`, endpoints `/api/ratings`) et un bouton « Partager l'application ». Le partage exige d'être membre connecté : la demande part au développeur (`/api/share/request`, `data/share_requests.json`), qui **accorde ou refuse** dans la section « 8 — Autorisations de partage » de son mode développeur (`/api/share/requests`, `/api/share/decide`). Une autorisation accordée vaut 24 h ; un refus bloque le partage. Web Share API avec copie du lien en repli. Les images de cartes sont servies **cache d'abord** par le service worker (`/mobile/assets/cards/`) : téléchargées une seule fois, elles sont intégrées à l'application et ne consomment plus de forfait 4G. Le réseau reste prioritaire pour tout le reste. Les cases du deck sont **propres et classiques** : image seule, sans petits numéros ; codes, niveaux, statistiques et explications restent dans le panneau d'analyse détaillé en dessous.

69. **Assistant de deck — mieux que le Deck Wizard officiel** : inspiré du « Deck Wizard » de Supercell (novembre 2026 : construction autour de cartes verrouillées, archétype nommé, coût moyen, conseil de jeu, plusieurs suggestions, slots Évolution/Héros/Wild déjà remplis), l'application propose un bouton « ✨ Générer des decks intelligents » qui produit **3 suggestions** à partir des cartes possédées et des cartes verrouillées. Chaque suggestion affiche nom d'archétype, élixir moyen, score, plan de jeu, slots spéciaux conformes (max 2 évolutions, 2 héros, 3 spéciales), les 8 cartes et un bouton « Utiliser ce deck ». Les 3 suggestions utilisent **trois win conditions et trois archétypes différents**, avec un tirage variable à chaque génération : jamais trois decks « cycle rapide » quasi identiques. L'assistant ajoute ce que le Wizard officiel n'a pas : analyse détaillée intégrée (polygone, forces/faiblesses, courbe expliquée, quand jouer chaque carte), respect strict des règles et navigation entre suggestions. Le guide des stratégies est un **menu repliable visible par tous les membres** : chaque stratégie s'ouvre d'un clic et affiche ses **8 decks en miniatures compactes** (4 colonnes, images seules, titre complet au survol), avec principe, synergie et plan d'attaque. Aucun long texte permanent : tout reste replié par défaut sauf la stratégie sélectionnée. Se renseigner sur les mises à jour officielles avant toute amélioration du générateur.

70. **AMR League temps réel, ambiances musicales et annonce des mises à jour** : le tableau AMR est stocké côté serveur (`data/amr_league.json`) : inscriptions, points, couronnes et résultats. Le développeur saisit le score d'un combat (`/api/amr/result`) ; le gagnant passe automatiquement au tour suivant et tous les membres voient le changement en direct (poll). Le graphisme est une vraie hiérarchie (Barrages → Quarts → Demis → Finale) avec liaisons bleues, cartes bordées d'or et gagnant étoilé — pas un simple tableau. Trois ambiances musicales calmes sont disponibles dans le panneau 🎵 : 🌿 Zen (très calme), 🌙 Douceur (lente), ✨ Éveil (un peu vive) ; tempos et tonalités différents, choix mémorisé. À chaque mise à jour, un **petit motif de suspense** (notes graves montantes) attire l'attention, puis revient la **sonorité de base « ting »** (et les 3 alertes de fin de mise à jour). À chaque nouvelle version, une **annonce centrale transparente et calligraphiée** apparaît 8 secondes (titre, notes, couronne animée), refermable au clic, en plus du panneau « Nouveautés ». L'API publique Clash Royale ne permet pas de lire les résultats d'un combat privé en direct : les résultats sont donc saisis par le développeur puis diffusés en temps réel ; un lien de profil joueur peut être associé à chaque inscrit.

71. **Diffusion, disposition du deck et manuel de reprise** : la console admin contient un panneau « 📡 Diffusion & partage » avec le lien de l'application (copie en un clic) et des accès directs vers YouTube Live Studio, Twitch Dashboard, TikTok Live et Discord. L'utilisateur se connecte lui-même dans la page ouverte et confirme ; aucun identifiant n'est stocké dans l'application. Les cartes du deck s'affichent **entièrement, jamais coupées** (`object-fit: contain`) ; les membres choisissent la disposition **4 × 2 (horizontal)** ou **2 × 4 (vertical)**, choix mémorisé (`cr_deck_layout`). Sur l'écran Decks, la grille du deck est **fixe** (`position: fixed`, classe `on-decks`) pour rester à la même place pendant le défilement, et le sélecteur de cartes est **compact** (8 colonnes, images seules, comme dans Clash Royale). `MANUEL_REPRISE.md` à la racine contient la procédure complète pour continuer le projet sans assistant IA : structure, commandes, vérifications, sécurité et dépannage. Le tenir à jour à chaque évolution majeure.

72. **Connexions en direct — son dédié et gestion immédiate** : dès qu'un membre se connecte, le développeur (`devRole: owner` ou admin) reçoit un **son unique**, volontairement différent de tous les autres (timbre bois/cloche, notes 880 → 659 → 523 → 784 Hz, jamais le « ting » de mise à jour ni le suspense), et un message. La section « **9 — Connexions en direct** » du mode développeur affiche les 8 dernières arrivées avec l'heure et des boutons **Mute / Kick / Ban** pour agir immédiatement. Aucun son ni panneau chez les membres. Le signal repose sur la détection de nouvelles présences dans `/api/online/state` et ne se déclenche qu'une fois par arrivée.

73. **Langues et traduction automatique** : un sélecteur « Langue de l'application » (🎵 → réglages) propose 🇫🇷 Français, 🇬🇧 English, 🇪🇸 Español, 🇸🇦 العربية, 🇩🇪 Deutsch, 🇮🇹 Italiano, 🇵🇹 Português ; le choix est mémorisé (`cr_lang`). La traduction s'applique à **toute l'interface** (texte intégral, aucun abrègement) grâce à un dictionnaire complet et à un parcours du DOM, avec confirmation immédiate par message. Les messages de la messagerie sont traduits **automatiquement** dans la langue choisie via `/api/translate` (détection de la langue source, texte intégral, cache mémoire) et affichés sous le message original avec un badge `langue source → langue cible` et `dir="auto"` pour l'arabe. Les ambiances musicales s'appliquent immédiatement avec un aperçu audible et une confirmation. Aucun secret d'API n'est stocké dans l'APK.

74. **Réinitialisation de mot de passe en self-service** : les membres oubliant leur mot de passe cliquent sur « 🔑 Mot de passe oublié ? », saisissent leur pseudo et obtiennent un **code à 6 chiffres** valable 10 minutes (`POST /api/member/forgot`, `data/reset_codes.json`). Le code est **lié à l'appareil** qui l'a demandé (`cr_device_id`) et à son adresse IP. **Amendement du 27 novembre 2026 (choix de Youssef)** : la réinitialisation par **lien email vérifié** est désormais automatique (`/api/auth/email/request` → `/api/auth/email/verify` → `/api/auth/email/reset`), avec jeton opaque haché, 10 minutes, usage unique, 3 tentatives maximum et journal d'audit. Le code à 6 chiffres reste soumis à l'approbation manuelle du développeur (`POST /api/member/reset-decide`) ; un compte **sans email vérifié** continue d'exiger cette approbation, et le développeur garde la réinitialisation directe (`POST /api/member/reset`). Le développeur voit les demandes avec alerte dans le mode développeur (section 10) et dans la console admin (« Commandes totales »), peut **Approuver / Refuser**, lire et transmettre le code validé, ou réinitialiser directement le mot de passe. Au maximum une demande par minute et 3 tentatives, au-delà le code est invalide. Si une SMTP est configurée dans l'environnement (`CR_SMTP_HOST`, `CR_SMTP_USER`, `CR_SMTP_PASSWORD`), le code est envoyé par email ; sinon il est visible par le développeur dans la section « 10 — COMPTES MEMBRES → CODES EN ATTENTE » de son mode développeur, qui peut le transmettre. Le membre saisit code + nouveau mot de passe via `/api/member/reset-confirm`, ses anciennes sessions sont invalidées. Le développeur garde aussi une réinitialisation directe (`POST /api/member/reset`). Les comptes créés sur Render sont conservés dans `data/community.db` ; une réinitialisation immédiate du compte « Youssef tecno » a été effectuée.

75. **Commandes totales dans la console admin** : un panneau « 🛡️ Commandes totales » regroupe tous les pouvoirs du développeur sur la messagerie : supprimer un message par son ID (`POST /api/online/admin/delete`), supprimer **tous** les messages avec confirmation explicite (`POST /api/online/admin/delete-all`) et archiver tous les messages (`POST /api/online/admin/archive-all`). Toutes ces actions exigent le grade 5 ou le jeton développeur. La console affiche le résultat de chaque commande et des raccourcis vers la gestion des membres, des messages et de la maintenance. Aucune suppression ne se fait sans confirmation.


76. **Présentation professionnelle des decks générés** : le bouton génère **9 decks** modifiables. Chaque deck est une carte dorée avec en-tête (rang, nom, élixir moyen, note /100, bouton ✕ de suppression), grille de 8 cartes en 4 × 2 (image pleine, pastille d'élixir, **nom français complet**), mini-courbe d'élixir, plan de jeu en une phrase et détails repliables. Cliquer sur une carte ouvre un sélecteur avec recherche pour la **remplacer** ; la suppression d'un deck est immédiate. Les noms français viennent de l'API officielle Clash Royale (`locale=fr`, script `scripts/refresh_french.py`, `js/french.js`) avec repli sur la base du nom. Actions : ouverture dans Clash Royale, copie du lien et QR code recalculés après modification.

77. **Decks et stratégies — intégration et lisibilité** : la case du sélecteur est alignée et proportionnée à la grille ; verrouiller une carte l'insère automatiquement dans l'une des 8 cases (limites officielles des formes spéciales respectées) avec un badge numéroté **1 à 8** et l'état « Sélectionné ». Les 8 decks de chaque stratégie sont agrandis (2 colonnes sur mobile, 4 sur ordinateur), avec noms français lisibles et un **lien direct Clash Royale** par deck (`link.clashroyale.com/deck/fr?deck=...`), plus copie du lien en repli. Le repli des stratégies reste intact.

78. **Espace Decks en quatre sections** : la page Decks est organisée en quatre blocs numérotés et aérés : (1) génération par intelligence artificielle, (2) génération en verrouillant des cartes avec casier compact, badge numéroté 1-8 et propositions complètes actualisées à chaque changement, (3) génération simple en un clic (9 decks modifiables, lien et QR), (4) génération par stratégie (menus repliables, 8 decks lisibles, ouverture directe Clash Royale). Chaque bloc garde la palette dorée The Golden Beast, la couronne SVG, les noms français et les règles officielles des formes spéciales.

79. **Règle d'exécution permanente** : à chaque demande de Youssef, même un simple signalement, appliquer sans exception le cadre décrit dans `REGLE_EXECUTION_PERMANENTE.md` (racine et copie dans `data/`) : mémoire persistante lue et mise à jour (`DOCUMENTATION_TOTALE.md`, `MEMOIRE_CONVERSATIONS.md` append-only), modification directe dans la source, version/build/`noticeId`, synchronisation `deploy_ready` et `travail_live.json`, déploiement et vérification local/Render, ouverture/focalisation de la page de suivi en direct, audit complet et réparation des anomalies, contrôles `node --check` / `pytest` / `py_compile`, **une seule** sauvegarde `robocopy /MIR` suivie d'une vérification `/L`, puis réponse claire et concrète. Notes membres toujours professionnelles et sans détails internes.

80. **Bandeau de maintenance — nom affiché** : dans le bandeau, le cadre jaune, le message, l'estimation et l'écran de maintenance (site, application, console/API), le texte affiché est uniquement « **The Golden Beast est en maintenance** », sans « Youssef » devant. La calligraphie dorée reste nette, animée (or profond → or lumineux) et bien cadrée. Les identifiants techniques (pseudo admin, sauvegarde, URL, clés `cr_*`, `Liban1998$`, `.env`) et les noms de cartes en français ne changent pas.

81. **Affichage des noms de cartes partout** : dès qu'une icône de carte est affichée (sélecteur, grille des 8 cases, decks générés, assistant, stratégies, analyse, comparateur, modales), le **nom français** est visible sous l'image, avec les suffixes « Évolution » / « Héros » quand applicable, via `frName()` et `js/french.js`. Aucune icône sans nom, aucun nom anglais résiduel, police et espacement adaptés sans casser les grilles.

82. **Stabilité du rendu et nom de l'APK** : les zones, grilles, boutons et en-têtes déjà fixes ne bougent jamais lors d'une mise à jour ou d'une modification locale. La section « Génération de decks intelligents » reste cadrée sans débordement (minmax(0,1fr), ellipsis sur les titres). Le nom affiché dans l'APK (lanceur `strings.xml`, notifications, ressources embarquées et site distant) est uniquement **The Golden Beast** ; les ressources Android générées sont resynchronisées avec `mobile/www` à chaque livraison. Les identifiants techniques restent intacts.

83. **Contrôle de démarrage et stabilité des 9 decks** : `scripts/boot_check.py` vérifie à la demande (et au démarrage) la syntaxe Python, les tests, la cohérence version/build local–Render, l'état de `deploy_ready` et la synchronisation de la sauvegarde Bureau, puis écrit `data/boot_report.json`. Il est non destructif et ne touche ni aux secrets ni aux paquets. Les panneaux « Nouveautés » et l'annonce de mise à jour se ferment automatiquement lors de la navigation pour ne jamais masquer les decks générés. La grille des 9 decks utilise `minmax(0,1fr)` et des cellules `min-width:0` : cartes entières, noms français, pastilles d'élixir, suppression et actions alignés, sans débordement ni déchirure. Les éléments déjà fixes ne bougent pas.

84. **Immobilisme de l'interface** : l'ouverture/fermeture du mode développeur ne doit jamais déplacer, redimensionner ni réaligner une zone existante (en-tête, cartes, grilles, sections, navigation, messagerie). Le panneau est `position: fixed`, sans transition de mise en page, avec `contain: layout paint`, et `scrollbar-gutter: stable` réserve la place de la barre de défilement pour éviter tout saut horizontal. Seule la zone explicitement demandée peut changer.

85. **Icônes : contrôle, recadrage et préchargement** : `scripts/icon_check.py` vérifie la présence de chaque image de `assets/cards`, les noms français, le préchargement et les règles de cadrage, puis écrit `data/icon_report.json`. `scripts/generate_icon_preload.py` génère `sw-icons.js` avec les 186 icônes et les ajoute au cache du service worker : aucune image n'est téléchargée à l'écran. Toutes les icônes utilisent `object-fit: contain`, `aspect-ratio: 1/1` et `max-width: 100%`, avec nom français visible et style doré The Golden Beast. Aucun élément déjà fixe ne bouge. Un bouton « ● Mise à jour » avec point rouge pulsant s'affiche chez les membres dès qu'une nouvelle version est détectée ; l'application reste utilisable si le membre ne clique pas, et le clic applique proprement la mise à jour.

86. **Mise à jour de l'APK sur place** : les variantes debug et release partagent le même `applicationId` (`com.youssef.clashintel`) et la même signature release afin qu'une installation remplace l'application existante au lieu de créer un deuxième lanceur sur le bureau. Le nom et l'icône du lanceur viennent de `strings.xml` et des ressources `mipmap`, donc ils changent avec l'APK installé ; l'interface, elle, se met à jour immédiatement via `version`/`noticeId` avec barre de progression et bouton « Mise à jour ». Le cache des icônes est régénéré à chaque version (`blackbeast-vX`), donc les images changent aussi. Le service worker précharge `sw-icons.js` et l'avatar.

87. **Parcours de mise à jour fiable pour les anciennes versions** : un bouton « ⬆️ Mise à jour disponible » est placé **en haut à gauche** et ouvre un panneau clair avec progression, compte à rebours réel basé sur `Date.now()`, bouton « Mettre à jour maintenant » et lien de téléchargement de l'APK. La barre utilise une durée courte (6 s), un intervalle de 200 ms et un `setTimeout` de sécurité : le compte ne peut plus rester figé sur zéro et le rechargement est garanti. L'application reste utilisable si le membre ne clique pas. Aucun élément fixe n'est déplacé. Le nom et l'icône du lanceur APK changent avec l'APK installé (même paquet, même signature) ; pour une PWA déjà installée, le navigateur peut demander une réinstallation.

89. **Explication et remplacement de l'ancienne application** : le panneau de mise à jour explique clairement pourquoi le nom et l'icône du lanceur restent anciens après une mise à jour du contenu (ils sont gravés dans l'APK installé). Il propose un menu avec « Gérer / retirer l'ancienne application » (ouverture des réglages Android via le pont natif `openAppSettings`) et « Copier le lien de téléchargement ». L'APK garde le même paquet et la même signature, donc l'installation remplace l'application existante sans doublon. À chaque réponse, une suggestion d'amélioration est proposée à Youssef (règle 23 renforcée).

90. **Mises à jour en arrière-plan et limite réelle du lanceur** : Android n'autorise pas le remplacement silencieux de l'APK, de son icône ou de son nom sans installer une nouvelle version (seul le Play Store peut le faire sans intervention). Le projet utilise donc `DownloadManager` via le pont natif `downloadUpdate()` : le téléchargement continue quand l'application est fermée et une notification système invite à installer. Le compte à rebours est calculé sur `Date.now()` avec intervalle 200 ms et **deux** watchdogs (`DURATION+600 ms` et `DURATION+2500 ms`) : plus aucun « 0 s » figé. Le service worker met à jour les fichiers web en arrière-plan ; l'APK doit être installé pour changer l'icône et le nom du lanceur.

91. **Rythme de travail et transparence** : plusieurs demandes successives n'entraînent jamais de précipitation ni de désordre ; les modifications sont appliquées les unes après les autres, dans l'ordre, avec vérification après chacune. La mémoire est mise à jour à chaque tâche terminée, la page de suivi affiche en direct ce qui est fini et ce qui reste en cours, et un contrôle qualité vérifie l'absence de régression. Les suggestions d'amélioration sont proposées à chaque réponse.

92. **Sélection d'interface pour diagnostic** : le mode `?annotate=1` permet de glisser sur une zone ; le rapport (sélecteur, texte, position, dimensions) est automatiquement enregistré dans `localStorage.cr_annotation`, en plus d'être affiché et copiable. L'assistant peut ainsi lire précisément la zone signalée par Youssef et corriger uniquement cette partie, sans déplacer le reste. Cette méthode est à utiliser dès qu'un défaut de cadrage ou d'alignement est signalé.

93. **Mise à jour APK native et stabilité de la grille** : le bouton « Mettre à jour » déclenche `DownloadManager` depuis l'application (plus d'ouverture dans Chrome), puis `installUpdate()` lance l'installation de l'APK téléchargé via `FileProvider`. Le numéro de version affiché par le pont natif vient de `BuildConfig.VERSION_NAME` : il change avec l'APK installé. Les cellules du deck utilisent `aspect-ratio:1`, `min-height:0`, `overflow:hidden`, image absolue et nom en surimpression : leur taille reste identique après chaque ajout de carte. Deux boutons compacts ▦/▤ permettent de choisir le format horizontal ou vertical.

94. **Bouton de vérification APK** : le panneau de mise à jour contient un bouton « 🔍 Vérifier l'APK » qui compare la version installée (renvoyée par le pont natif `getConfig` / `BuildConfig.VERSION_NAME`) à la version serveur (`/api/version`). Résultat affiché en clair : ✅ si à jour, ⚠️ si une mise à jour est disponible (avec les deux versions). Hors APK (navigateur), la version serveur est affichée. Aucun élément fixe n'est déplacé.

95. **Authentification par email et connexion Google (plans 1 à 3)** : l'identité d'un membre repose sur `member_accounts` (mot de passe PBKDF2, email) et `member_identities` (fournisseur `email` ou `google`, sujet, email, vérification). Une adresse email vérifiée = un seul compte ; aucun grade n'est accordé automatiquement. Le **lien magique** est envoyé par SMTP Gmail (`CR_SMTP_*`) : jeton opaque dont seul le hash SHA-256 est stocké (`data/auth_tokens.json`), 10 minutes, usage unique, 3 tentatives, 1 envoi/minute par objet, journal `data/auth_audit.json` sans secret ni IP en clair. Il permet la connexion, la confirmation d'adresse et la réinitialisation du mot de passe (amendement règle 74). `GET /api/auth/config` pilote l'affichage des boutons : aucun bouton Google tant que `GOOGLE_CLIENT_ID`/`GOOGLE_CLIENT_SECRET` ne sont pas renseignés. Le flux Google est OAuth 2.0 / OpenID Connect avec `state` anti-CSRF et PKCE S256, échange de code côté serveur, validation du ID token (audience, émetteur, expiration, email vérifié), liaison à un compte existant ou création propre, puis ticket à usage unique vers `/mobile/?google_ticket=...` (jamais de jeton de session dans l'URL). Google interdisant l'OAuth dans une WebView, l'APK ouvre le flux via le pont natif `openExternal` (navigateur système) ; la PWA et le navigateur utilisent `window.open`. Aucun secret n'est embarqué dans l'APK ni poussé dans un dépôt.

96. **Immobilisme, antidote et finition visuelle (27 novembre 2026)** : toute fonctionnalité ou donnée créée dans le site (arène, tournoi, deck, message, compte) doit avoir son **antidote** — un contrôle de suppression ou de réinitialisation explicite accessible dans le mode développeur. Les arènes disposent désormais de la carte « 11 — ARÈNES (ANTIDOTE) » : supprimer une arène, retirer un joueur, tout effacer (`/api/brackets/admin/delete`, `/leave`, `/clear-all`, réservés au développeur ou grade 4+). Règle d'or « poison / médicament » : tout ce qui n'est pas ciblé par une demande reste strictement fixe — position, dimensions, marges, grilles, barres d'outils, badges et structures — à l'ouverture du mode développeur comme au défilement. Le thème général utilise un blanc cassé gris-bleu reposant (`#dfe7ee`) avec panneaux `#f4f7fa`, calligraphie dorée et lisibilité intactes. Le bandeau de maintenance sépare la marque calligraphiée animée du suffixe « est en maintenance » pulsant ; le titre « TABLEAU DE BORD » est en calligraphie propre, centrée et sans coupure. Les libellés « carte obligatoire / carte exclue » sont retirés au profit d'un affichage sobre centré sur « Stratégie » ; chaque stratégie affiche une explication structurée (principe, pourquoi, synergie, étapes d'attaque) et la note de méta du mois. Les decks générés sont légèrement compactés (cartes, QR, badges) avec courbe décalée vers le bas. La grille du deck reste centrée et alignée sans recouvrir l'en-tête ni le bandeau. La page « À propos » remplace la photo ronde par un emblème doré sans visage humain et son pied de page par un bloc soigné.

97. **Compilation APK fiable** : `mobile/android/gradle.properties` doit contenir `android.useAndroidX=true` et `build.gradle` doit activer `buildFeatures { buildConfig = true }`, sinon la compilation échoue sur `BuildConfig.VERSION_NAME`. Le script `scripts/build_apk.ps1` interrompt désormais la copie finale si Gradle échoue : aucun ancien APK ne peut plus être renommé avec une version récente. Après compilation, vérifier que l'APK embarque le bon `assets/version.json`, le copier dans `downloads/app.apk` et `deploy_ready/downloads/app.apk`, pousser avec `git add -f`, puis contrôler que le fichier servi par `/download/app.apk` est byte pour byte identique à l'APK compilé.

98. **Protection de l'administrateur et présence fiable** : l'administrateur/développeur connecté ne peut **jamais** se kick, se ban ni se mute lui-même — contrôle serveur insensible à la casse (`_is_self_target`) sur `/api/admin/kick` et `/api/online/admin/<action>`, retour `403` explicite, et masquage des boutons Kick/Ban/Mute sur sa propre ligne dans la console admin et « Connexions en direct ». Les actions sur les autres membres restent intactes. La présence est maintenue par un heartbeat léger `/api/online/ping` toutes les 10 secondes avec TTL porté à 45 secondes : plus de déconnexion fantôme en onglet arrière-plan. Le point vert et le pseudo de connexion s'affichent dans la liste des membres, la console admin et le suivi développeur. La carte « 12 — PRÉSENCE EN LIGNE » permet d'actualiser, de réinitialiser les présences périmées et de retirer un membre (antidote règle 96), sans jamais viser la session courante.

99. **Méthode de référence, concentration et vocabulaire Clash Royale** : avant toute commande ou modification de code/syntaxe, consulter une référence officielle ou fiable (MDN pour HTML/CSS/JS, documentation Python, notes officielles Supercell pour le vocabulaire et les mécaniques Clash Royale) afin d'éviter les fautes de syntaxe et les incohérences. Rester strictement concentré sur la demande : aucun élément non ciblé ne bouge, aucune régression n'est introduite. S'inspirer de l'univers et des codes du jeu (8 cartes, Évolutions, Héros, ligues, couronnes, arènes, Deck Wizard) pour les libellés et les explications. Respecter l'ordre du projet : références → modification → version/build/`noticeId` → MD et mémoire append-only → tests → synchronisation → déploiement → sauvegarde miroir unique. La catégorie développeur « OUTILS SPÉCIAUX COMMANDE » regroupe en petits carrés mesurés (CSS Grid `repeat(auto-fit, minmax(78px,1fr))`, `aspect-ratio:1/1`, `min-width:0`, `overflow:hidden`) l'avertissement de mise à jour, la maintenance, le blocage majeur ON/OFF, le message, la vérification de version et la réinitialisation de l'alerte. Le bandeau « Mise à jour effectuée » s'affiche après rechargement ; le blocage majeur ferme la page aux membres mais jamais au propriétaire, et dispose toujours de son antidote.

100. **Arènes temps réel, cases verrouillées et APK couronné (cible 2.2.3)** : la version cible reste **2.2.3** sur demande explicite ; si un prompt mentionne une version antérieure (2.2.1, 2.2.2), la corriger vers 2.2.3. Le signal `noticeId` est rafraîchi (`2026-11-27-v2.2.3-b88-arenes-apk`) pour forcer le rechargement des APK déjà installés sans changer le numéro de version. Les arènes assignent une case choisie (1 à 8), libèrent immédiatement la case sur départ volontaire ou expulsion développeur, et verrouillent la place avec « Valider / Bloquer ma place ». Le statut `fighting` n'est annoncé que côté serveur quand toutes les cases sont verrouillées **et** qu'au moins un joueur verrouillé est réellement connecté : le clignotement vert n'invente jamais de combat. Un antidote développeur « Déverrouiller les cases » rouvre l'arène. L'APK 2.2.3 est signé avec le même paquet et la même clé que la version précédente (mise à jour en place, aucune désinstallation sauf changement de signature — ce qui n'est pas le cas ici). Son icône est l'emblème doré à la couronne de la page « À propos », sans visage humain, décliné en mipmaps et en icônes PWA. La page de mise à jour et la page d'installation n'affichent qu'un seul bouton de téléchargement clair « Télécharger la dernière version APK » pointant vers `/download/app.apk`.

101. **Persistance fusionnée et présence authentifiée (v2.2.4)** : toute mise à jour de paramètres utilise `_merge_json()` (lecture, fusion des seules clés fournies, écriture atomique via fichier temporaire) — aucun ancien réglage n'est effacé. Le message et le drapeau de maintenance sont préservés quand une commande ne les modifie pas, et la désactivation remet toujours `full` à `false` : le blocage est immédiatement réversible pour les membres, le propriétaire garde l'accès. Les préférences sonores du navigateur fusionnent avec les clés existantes de `cr_sound_prefs`. La présence exige un compte membre : `/api/online/state` et `/api/online/ping` refusent un pseudo sans compte (sauf administrateur reconnu), et l'inscription sans pseudo ni mot de passe génère automatiquement `Membre-XXXX` avec un mot de passe conservé sur l'appareil. Un bandeau vert « N en ligne » avec la liste des pseudos connectés s'affiche au-dessus du compteur, actualisé avec la même source serveur que la liste des membres, sans fausse donnée ni déconnexion fantôme. Les tests couvrent explicitement la conservation des paramètres, le cycle maintenance et le compte obligatoire.

102. **Comptes officiels / démo et IP de connexion (v2.2.5)** : toute référence à une version antérieure dans une demande (par exemple 2.2.3 alors que le projet est en 2.2.4) est automatiquement corrigée vers la version courante avant publication ; aucune régression ni rétrogradation. Les comptes peuvent être marqués `is_demo` à l'inscription ou depuis le mode développeur (`/api/member/demo`) : ils n'apparaissent jamais dans la liste des membres ni dans les statistiques réelles vues par les membres, mais sont signalés « DÉMO » dans la console admin et le suivi développeur. L'adresse IP est résolue côté serveur via `_client_ip()` (en-têtes `X-Forwarded-For` puis `X-Real-IP`, repli sur `remote_addr`, sans crash si absent), stockée dans `presence.ip` et Actualisée par le heartbeat. Elle n'est **jamais** exposée aux membres : `/api/online/state` ne l'ajoute que si la requête porte un jeton développeur valide ; la console admin et le mode développeur l'affichent en temps réel avec le pseudo et le point vert. La vues membres reste épurée et professionnelle.

103. **Authenticité au millimètre près vers les APK externes, synchro des suppressions et comptes officiels (v2.2.6)** : toute action du développeur (suppression de messages, modération, maintenance, paramètres, mise à jour) doit se propager fidèlement et en temps réel vers le site ET vers les APK installés par les membres via le lien public. Les suppressions sont journalisées dans `message_events` et annoncées par `/api/online/state` (`deletedIds`, `purgeAt`) : chaque client — y compris l'APK externe — retire définitivement les messages concernés, qui ne peuvent ni rester affichés ni revenir. La parité local / Render / APK est vérifiée au millimètre près (version, build, `noticeId`, fichier servi byte pour byte). La production n'utilise **que des comptes officiels en ligne** : l'inscription publique crée toujours `is_demo=0`, aucun compte fictif n'est activé par défaut, et le mode développeur dispose d'une purge des comptes démo. La présence reste fiable (point vert, pseudo, IP réservée au développeur, heartbeat 10 s, TTL 45 s). Un avertissement cliquable « 📥 Télécharger l'application » accompagne le point rouge de mise à jour et ouvre `/mobile/install/`, page qui affiche la version APK courante en direct et dont le bouton pointe vers `/download/app.apk` aligné sur l'APK recompilé. Règles rappelées : temps réel fonctionnel, immobilisme de tout ce qui n'est pas ciblé, encodage UTF-8 propre, vérification web avant commande/syntaxe, inspiration du vocabulaire Clash Royale, protection anti-self-kick administrateur, et « poison / médicament » (chaque commande dangereuse a son antidote dans le mode développeur).

104. **Version APK supérieure obligatoire et nommage distinct (v2.2.7)** : à chaque compilation, `version`, `build` et `versionCode` doivent être strictement supérieurs à la compilation précédente, vérifiés par `scripts/build_apk.ps1` contre `data/last_apk_build.json` avant tout Gradle. Le binaire porte explicitement sa version et son build dans son nom (`ClashIntelligence-vX.Y.Z-bN.apk`) : jamais un fichier figé réécrit sous le même nom. Les métadonnées (version, build, nom de fichier, SHA-256, taille, horodatage) sont enregistrées après succès. `/download/app.apk` est toujours synchronisé avec le tout dernier APK compilé et vérifié byte pour byte ; `/mobile/install/` affiche la version courante en direct via `/mobile/version.json`. Même paquet `com.youssef.clashintel` et même signature release sont conservés pour la mise à jour en place. Un test automatique simule une APK externe démarrant avec un ancien `noticeId` (`v2.2.6-b91`) : la version supérieure, le `noticeId` renouvelé, la disparition définitive d'un message supprimé (`deletedIds`) et le lien de téléchargement doivent être constatés.

105. **Messagerie et lecteur de notes vocales (v2.2.8)** : le lecteur audio natif est remplacé par un lecteur centré dans la bulle de message, contenu dans `width:min(320px,100%)`, `max-width:100%` et `box-sizing:border-box` : aucun carré ne traverse ni ne déborde de l'écran. Il offre un bouton lecture/pause, une barre de progression et la durée lisible en `m:ss`, sur PC comme sur mobile/APK. Les messages conservent le temps réel, la suppression effective et l'alignement établi ; seuls le contraste dark-gold et l'espacement de la messagerie sont soignés. Aucun paramètre existant (configuration, maintenance, présence, préférences, réglages admin/développeur) n'est réinitialisé ou écrasé ; toutes les autres sections restent strictement immobiles. Encodage UTF-8 propre, sans « ? » parasite.

106. **Alignement à droite et enregistrement vocal fiable (v2.2.9)** : tous les messages et lecteurs de notes vocales sont alignés à droite dans `#chat-messages` (`align-self:flex-end`, `margin-left:auto`, `max-width:92%`), sans chevauchement ni débordement, sur PC, mobile et APK. La capture vocale choisit un codec pris en charge (`webm/opus`, `mp4`, `3gpp`, `ogg`), adapte l'extension au MIME réel, demande les permissions avec des messages explicites (refus, absent, occupé), vérifie la session membre avant l'envoi et remplace `arrayBuffer` par `FileReader` sur les WebView anciennes : aucun échec silencieux. La suppression développeur retire aussi le fichier joint (surtout la note vocale) du stockage serveur, en plus de la journalisation `deletedIds`/`purgeAt` propagée au site et aux APK externes.

107. **Bouton « Supprimer » direct dans la messagerie (v2.2.10)** : chaque message affiche, pour l'administrateur/développeur uniquement, un bouton cliquable explicite « 🗑 Supprimer » dans sa bulle, aligné à droite sans casser le cadrage ni le lecteur vocal. Le simple membre ne voit aucun bouton de suppression. Au clic : confirmation, appel immédiat à `/api/online/admin/delete`, retrait local du message, suppression du fichier joint côté serveur, puis propagation par `deletedIds`/`purgeAt` à tous les clients connectés, y compris les APK externes. Le message supprimé ne réapparaît ni au rechargement ni à la synchronisation.

108. **Membres dédupliqués, présence fiable et droits complets (v2.2.11)** : `/api/online/state` ne renvoie que les présences réellement actives (TTL 45 s), supprime les entrées plus anciennes que 24 h et déduplique les pseudos insensibles à la casse : un membre reconnecté ou avec plusieurs sessions n'apparaît qu'une seule fois. Le client applique la même déduplication à la liste et aux connexions en direct ; le compteur « N en ligne » et le point vert reflètent la source serveur, avec IP réservée au développeur/admin. La gestion des membres offre désormais « 🚪 Faire sortir » (`/api/member/kick` : présence et sessions supprimées, compte conservé) et « 🗑 Supprimer membre » (`/api/member/delete` avec confirmation : compte, sessions, identités, messages et fichiers joints supprimés, événements `deletedIds` propagés). Ces deux actions exigent le développeur/admin et refusent toujours de viser la propre session de l'administrateur (anti-self-kick maintenu).

109. **Identité officielle unique et présence temps réel partagée (v2.2.12)** : l'inscription Crée un compte une seule fois (`member_accounts.nick` unique, insensible à la casse) ; la connexion renvoie et enregistre toujours le pseudo officiel tel qu'il a été créé, jamais la casse saisie. `_official_nick()` canonise entrées/sorties/heartbeat et supprime les variantes de casse dans `presence`, donc aucun second nom, doublon ou utilisateur fantôme à la reconnexion. `/api/online/leave` et `/api/member/logout` retirent immédiatement la présence : le nom quitte la liste en temps réel. Les membres voient qui est en ligne, y compris l'administrateur/développeur ; l'administrateur voit tous les connectés une seule fois chacun, avec IP réservée au mode développeur/admin.

110. **Identité fixe, sessions saines, gestion « Accepter » et connexion simplifiée (v2.2.13)** : le developpeur dispose d'une réinitialisation propre des sessions/présences résiduelles (`/api/member/sessions/reset`) et d'une action « ✅ Accepter » (`/api/member/approve`, avec anti-self-kick) pour valider un membre ; le statut approuvé est visible dans la présence et la console admin. Chaque nouvelle APK porte un nom distinct incluant version supérieure et build (`ClashIntelligence-vX.Y.Z-bN.apk`) ; `/download/app.apk` est synchronisé et vérifié byte pour byte. Pour un membre déjà connecté, le formulaire de connexion est masqué et seule la session active avec déconnexion est affichée. Pour un non-membre, la création de compte par pseudo + mot de passe reste claire. La connexion par e-mail/Gmail est désactivée pour l'instant et un message propre indique qu'elle arrive bientôt.

111. **Briques structurelles APK : interface embarquée et mise à jour intégrée (v2.2.14)** : l'APK ouvre immédiatement `file:///android_asset/index.html` — interface, styles, scripts, icônes et emblème doré embarqués — puis synchronise les données en temps réel avec l'API distante (membres, chat, arènes, maintenance, suppressions, versions). Un cache local `cr_cached_state` conserve la dernière présence et les derniers messages : en cas d'indisponibilité réseau, l'écran reste lisible avec un message clair au lieu d'un écran vide. La mise à jour ne redirige plus vers Google/Chrome : le client compare la version serveur à `BuildConfig.VERSION_NAME`, télécharge via `DownloadManager` avec un fichier distinct `TheGoldenBeast-vX.Y.Z-bN.apk`, affiche la progression réelle (octets reçus/total) puis lance `installUpdate()` via `FileProvider` avec le même `applicationId` et la même signature. Aucun lien navigateur ne subsiste dans le panneau de mise à jour.

112. **Exécution intégrale des instructions, causes racines et outils disponibles (v2.2.14)** : toute demande de Youssef est exécutée jusqu'à son terme, par tous les moyens locaux sûrs disponibles. En cas d'erreur (stderr, plugin, commande, test, écran), identifier la cause racine au lieu de contourner ou d'ignorer le symptôme, appliquer un correctif dans la source de vérité puis revérifier. Si un outil ou une bibliothèque manque, vérifier s'il peut être installé localement sans risque ; sinon le signaler clairement et poursuivre avec les outils présents sans bloquer la tâche.

113. **Zéro régression transversale entre fonctionnalités (v2.2.14)** : toute modification d'un module (paramètres, mode développeur, maintenance, présence en ligne, constructeur de decks, messagerie, mises à jour) impose une vérification explicite des fonctionnalités voisines. Un clic, un basculement ou une sauvegarde ne doit jamais casser une autre surface ni écraser silencieusement des réglages déjà enregistrés. Les contrôles de non-régression font partie de la même tâche et sont consignés dans les notes de suivi.

114. **Ouverture et fermeture garanties sur chaque surface d'interface (v2.2.14)** : tout modal, tiroir, panneau, onglet, overlay ou sous-vue qui s'ouvre doit posséder un bouton de fermeture explicite, une remise à zéro propre de son état et, quand c'est pertinent, la fermeture par Échap ou par clic sur le fond. Aucun écran ne doit pouvoir rester bloqué ouvert, y compris après une erreur réseau, un rafraîchissement ou un changement de rubrique.

115. **État interconnecté et persistant sans perte (v2.2.14)** : paramètres, autorisations et actions du mode développeur (modération et suppression des messages des membres, gestion des comptes), maintenance et présence temps réel lisent et écrivent via une source de vérité unique, avec des mises à jour non destructives (`_merge_json` ou équivalent). Modifier un réglage ne doit jamais effacer les autres ; l'activation ou la désactivation de la maintenance restent réversibles, bloquent les membres non administrateurs quand elle est totale et laissent toujours l'administrateur/développeur accéder au site.

116. **Visibilité locale en direct et aperçu temps réel (v2.2.14)** : pendant tout travail local, la progression est visible étape par étape et la vue du site `http://127.0.0.1:5001/mobile/` reste ouverte/rafraîchie dans le navigateur intégré pour que Youssef suive les changements et les audits en direct. Si une automation de curseur/souris est disponible sur la machine, elle est utilisée proprement pour démontrer les parcours ; sinon l'indisponibilité est signalée explicitement, tout en montrant les mises à jour live du navigateur, du terminal et des fichiers.

117. **Curseur automatisé visible en local (v2.2.14)** : pendant le travail local, dès qu'un outil ou script d'automatisation de souris/curseur est disponible sur la machine de Youssef, le curseur est déplacé visiblement étape par étape pour montrer les actions en direct. Si l'outil est absent, l'indisponibilité est signalée clairement sans bloquer l'exécution, et les mises à jour live du navigateur, du terminal et des fichiers restent affichées.
118. **Flux développeur latéral en temps réel (v2.2.14)** : pendant tout update ou tâche locale, un panneau réservé au développeur/admin s'affiche à droite de l'application avec l'étape en cours, sans jamais exposer de détails internes aux membres ordinaires. Ce panneau possède toujours une fermeture fiable (bouton explicite, Échap et clic hors cadre) et ne reste jamais bloqué ouvert.
119. **Raisonnement anglais, rapport français (v2.2.14)** : l'analyse, la planification, l'exécution technique et les vérifications sont menées en anglais pour la précision, tandis que le rapport final remis à Youssef est rédigé en français clair et complet.
120. **Entrée et sortie garanties à tous les niveaux + bascule directe du flux latéral développeur (v2.2.14)** : tout élément, tiroir, modale, panneau, sous-panneau, onglet ou parcours interactif, à quelque profondeur que ce soit, possède toujours un déclencheur d'ouverture visible et une sortie fiable (bouton de bascule, bouton de fermeture ou retour), sans piéger l'utilisateur ni déplacer les structures fixes existantes. Le flux latéral en temps réel du développeur dispose d'un bouton de bascule dédié placé juste à côté de « Mode développeur » dans l'en-tête en haut à droite : un clic ouvre le panneau, un second clic le ferme proprement, et ce bouton reste visible uniquement pour le développeur/propriétaire.
121. **Mode développeur compact en terminal + flux live lisible (v2.2.14)** : le Mode développeur est assemblé dans un cadre compact de style terminal/console, avec des sections bien délimitées, des interrupteurs ON/OFF explicites « Activer / Désactiver » pour chaque option booléenne et des actions distinctes, sans perte des réglages existants ni déplacement des éléments fixes. Le flux latéral du développeur affiche en permanence un indicateur d'état, un horodatage de dernière actualisation, une barre de progression et des étapes numérotées lisibles ; son ouverture et sa fermeture restent instantanées et ne modifient pas la mise en page du site.

122. **Actions « Supprimer » et « Archiver » sur chaque entrée du flux live (v2.2.14)** : à chaque actualisation du flux local réservé au développeur/admin, chaque entrée affichée expose deux actions cliquables et accessibles, « Supprimer » et « Archiver ». La suppression retire immédiatement l'entrée de la vue et la persiste localement ; l'archivage déplace l'entrée dans un historique consultable sans la perdre. Les actions sont réservées à un développeur/admin authentifié, ne modifient ni la géométrie des éléments fixes ni les autres réglages, et toute vue de confirmation ou d'archive possède une entrée et une sortie propres (bouton, fond et Échap).

123. **Musique d'ambiance locale en boucle, volume exact et clics variés (v2.2.14)** : la musique d'ambiance est une piste audio locale unique, chargée depuis le projet et répétée en boucle continue après la première interaction autorisée par le navigateur ; les trois anciennes ambiances générées sont retirées. La barre de volume atteint exactement 100 % sans espace vide à droite et la réduction du volume est progressive et réactive, sans écraser les préférences enregistrées. Au moins quatre à cinq sons de clic distincts et agréables (pop doux, tap net, carillon, tic de sélection, bascule d'action) sont joués sur les icônes et interactions, sans chevauchement ni perte des réglages de son. Ces changements restent locaux jusqu'à validation explicite.

124. **Archivage complet sans blocage, contrôle total Supprimer/Garder et flux instantané avec progression par étape (v2.2.14)** : l'archivage d'une ou de toutes les entrées du flux déplace immédiatement chaque élément visé dans l'archive, sans qu'aucun ne reste bloqué dans le flux actif, et un nouvel ordre ou une nouvelle tâche est reflété immédiatement par `travail_live.json`, la page de suivi et le flux latéral, sans effacer les décisions d'archivage ou de suppression déjà prises. Dans l'archive, chaque élément offre deux actions fiables : **Supprimer** (retrait définitif) et **Garder** (restitution propre dans le flux actif), avec ouverture et fermeture garanties et sans déplacement des éléments fixes. Chaque étape affiche en bas une barre de progression compacte avec pourcentage, de 0 % à 100 %, qui suit l'avancement en direct jusqu'à la fin de l'étape.

125. **Conformité Clash Royale, cards jaunes synchronisées, contrôle Poison & Antidote et confort de défilement (v2.2.14)** : la génération et l'affichage des decks suivent les contraintes annoncées par le développeur — 8 cartes, au maximum 2 Évolutions, 2 Héros/Champions avec au plus 1 Champion, et 3 cartes spéciales au total — en s'appuyant sur les informations officielles disponibles lors de la vérification en ligne (page Supercell Clash Royale consultée; les détails précis de composition n'ont pas pu être extraits des sources consultées lors de ce contrôle local, aucune règle non vérifiée n'est donc inventée). Les Évolutions, Héros, cartes récentes, méta et explications de stratégie sont présentés en français clair et varié, sans classement arbitraire des cartes spéciales. Lorsqu'une carte quitte le tableau des 8 cartes par clic, vidage ou remplacement, son surlignement jaune disparaît immédiatement de la grille. La section Decks est organisée en colonnes individuelles distinctes (catalogue/sélection, tableau des 8 cartes avec verrouillage automatique au clic, génération Méta toutes cartes avec plusieurs decks variés, génération Méta selon le niveau du joueur, aperçu/diagnostic d'équilibre), avec un alignement propre — notamment Deck 3 — et un lien direct `https://link.clashroyale.com/deck/fr?deck=...`. Chaque fonctionnalité interactive ou inscription (Arènes / AMR League, éléments du flux, etc.) dispose pour le développeur d'un outil « Poison & Antidote » clair et fiable permettant de supprimer, retirer ou réinitialiser l'élément avec confirmation et mise à jour propre de l'état, afin qu'aucune donnée ne reste bloquée. Enfin, le tableau du flux reste sans défilement horizontal, la barre supérieure droite reste bleu marine, « RS Professionnel » reste fixe, et le panneau musique ainsi que le cadre des 8 cartes se masquent automatiquement lors d'un défilement vers le bas. Ces ajustements restent locaux jusqu'à validation explicite.

126. **Contenu du flux local en direct non figé (v2.2.14)** : dès que `travail_live.json` n'est plus en cours (`statut` ne contenant pas `en_cours`/`en cours`), le flux latéral réservé au développeur cesse d'afficher la tâche précédente : intitulé, détail, horodatage, indicateur d'état, barre de progression et étapes sont effacés, seul un état vide « Aucune tâche en cours. » reste affiché. La boîte elle-même ne disparaît pas et ne se ferme pas automatiquement : elle reste en place jusqu'à ce que le développeur la retire manuellement (bouton, fond ou Échap), afin qu'un travail en direct puisse être suivi puis vidé sans rester figé. Une nouvelle commande en cours réaffiche immédiatement un flux propre, sans ancienne entrée figée, sans décalage des éléments fixes et sans toucher aux archives ni aux droits d'accès. La page de suivi applique la même règle sur son contenu : la carte « Travail en cours » indique qu'aucune tâche n'est active au lieu de conserver le dernier libellé.

127. **Recherche web ciblée avant modification, exécution rapide et efficace (v2.2.16)** : avant chaque changement, une recherche web ciblée est effectuée pour intégrer les pratiques et données actuelles (Clash Royale, web, mobile, Android, notifications), en gardant comme source de vérité les pages officielles accessibles. Lors de ce contrôle local, la page officielle Supercell Clash Royale a pu être consultée (jeu de cartes en temps réel, cartes et Évolutions confirmées) mais les détails chiffrés de composition d'un deck n'ont pas pu être extraits des sources ouvertes ; les contraintes annoncées par le développeur sont donc appliquées sans inventer de règle supplémentaire. Le travail est exécuté avec efficacité : lectures ciblées, modifications directes et propres dans la source de vérité, vérifications immédiates, sans attente superflue ni perte de temps.

128. **Musique embarquée dans les ressources locales / APK, zéro consommation 4G répétée (v2.2.16)** : la musique d'ambiance est fournie dans les ressources locales de l'application (`mobile/www/audio`, `assets`/`res/raw` selon la cible native) et chargée depuis le périphérique, jamais re-téléchargée à chaque lecture. La documentation Android officielle confirme que `assets/` et `res/raw/` sont des ressources embarquées lisibles localement sans réseau ; la lecture en boucle, le volume progressif et les préférences enregistrées restent inchangés. Aucune règle ne doit obliger un membre ou un client à consommer son forfait 4G pour écouter la musique déjà présente dans l'APK.

129. **Génération continue et illimitée de decks équilibrés sur toutes les cartes (v2.2.16)** : la génération intelligente n'est plus limitée à trois lots/pages. Un nouveau clic produit un lot complémentaire de cinq decks équilibrés et variés, en puisant dans l'ensemble des cartes disponibles et en évitant de tourner en boucle sur les mêmes cartes. Les contraintes officielles annoncées (8 cartes, au plus 2 Évolutions, 2 Héros/Champions dont au plus 1 Champion, 3 cartes spéciales maximum) restent respectées, ainsi que les liens Clash Royale et les explications de stratégie en français clair.

130. **Deck en cours : Évolution et Héros seulement, proposition immédiate autour de la carte sélectionnée (v2.2.16)** : dans la construction du deck en cours, la mention « Spéciaux » est retirée pour ne conserver que « Évolution » et « Héros ». Lorsque l'utilisateur clique sur l'une de ces options avec une carte déjà sélectionnée, une proposition de deck complet intégrant cette carte est affichée immédiatement, en utilisant toutes les cartes du jeu et les mêmes contraintes d'équilibrage que la génération Méta. Aucune carte spéciale n'est placée arbitrairement et la sortie reste lisible en français.

131. **Message de mise à jour membres/clients soigné, lisible et sécurisé (v2.2.16)** : le message de mise à jour n'est plus un affichage brut : il est présenté dans une interface propre, bien cadrée, lisible et harmonieuse, avec un titre clair, un texte court, une action de mise à jour et une fermeture toujours garantie (bouton, fond et Échap). Aucun détail interne, technique ou d'IA n'est exposé aux membres et clients, et le message ne modifie pas les réglages sensibles ni la géométrie des éléments fixes.

132. **Flux direct immédiat dès l'audit initial, barre de pourcentage en bas (v2.2.16)** : dès le début d'une commande ou d'une tâche, avant le gros du travail et dès l'audit initial à 0 %, `travail_live.json`, `travail.html` et le flux latéral affichent la tâche en cours avec une petite barre de pourcentage placée en bas de chaque étape. Le pourcentage progresse en temps réel (0 % pendant l'audit, puis selon l'avancement réel de chaque étape jusqu'à 100 %) ; la boîte reste visible jusqu'au retrait manuel par le développeur, conformément à la règle 126, et aucun ancien contenu ne reste figé.

133. **Notification de mise à jour insistante et mise à jour automatique en un clic (v2.2.16)** : lorsqu'une mise à jour est disponible, les membres et les clients voient une notification bien visible et insistante, au graphisme soigné, correctement cadrée, avec un message clair et digne de ce nom, sans détails techniques internes. Un seul clic sur « Mettre à jour » déclenche la mise à jour automatique du cache, des données et de l'interface, sans boucle infinie, sans double action et sans perte des préférences. La notification possède une entrée et une sortie fiables, respecte les droits d'accès et ne modifie ni la configuration sensible ni les éléments fixes du site.

134. **Flux direct fiable en temps réel et outil développeur de sélection à la souris avec coordonnées exactes (v2.2.16)** : le flux direct (`travail_live.json`, `travail.html` et flux latéral) fonctionne en temps réel de façon fiable : affichage dès le démarrage de la commande, progression continue sans gel ni ancien contenu figé, rafraîchissement immédiat sur nouvel ordre et maintien de la vue active jusqu'à la fin complète validée `OK`, sans fermeture prématurée ; le retrait reste manuel par le développeur. Un petit bouton réservé au développeur active un tracé libre de rectangle/carré à la souris directement sur le site, avec un rendu de sélection Windows (fond bleu translucide `rgba(37, 99, 235, 0.18)` et bordure bleue nette). Dès le tracé, l'outil capture et affiche/enregistre les coordonnées exactes sur la page complète (`pageX`, `pageY`, `clientX`, `clientY`, `largeur`, `hauteur`, défilement, dimensions de l'écran et du document, éléments et sélecteurs présents dans la zone), avec copie facile et annulation/fermeture garantie par `Échap` ou bouton dédié, sans bloquer l'usage normal du site ni modifier la géométrie des éléments fixes.

135. **Exécution continue de tous les lots en local, recherche web systématique, flux direct temps réel sans bug, outils complets pour tout le site et préparation mobile/APK (v2.2.16)** : avant chaque modification, une recherche web ciblée est effectuée pour intégrer les bonnes pratiques et données à jour. Le flux direct démarre dès la seconde 0, progresse en continu sans figeage ni défilement horizontal et ne se ferme jamais avant la fin complète validée par `OK`. Tout le travail reste strictement local jusqu'à l'accord explicite de Youssef, avec une seule sauvegarde miroir `robocopy ... /MIR` en fin de cycle après vérifications.

136. **Application complète des 170 nouvelles idées (161-330) sans répétition, refonte des modes Decks, temps réel amis/membres/clients et verrouillage local (v2.2.16)** : les idées 161 à 330 sont appliquées une seule fois, sans doublon ni conflit avec les règles précédentes. Les modes *Constructeur* et *Sélection cartes* disposent d'icônes dédiées avec libellés normalisés, de colonnes alignées et d'une zone d'identité protégée contre tout chevauchement. Le temps réel affiche l'arrivée, le départ immédiat avec message, la durée de session et, uniquement dans la vue développeur, le nom, le rôle et les IP privée/publique validées ; aucune IP n'est exposée aux membres ou clients. Le flux direct reste actif dès la seconde 0 jusqu'à `OK`, sans gel ni défilement horizontal. Aucun `git push`, déploiement Render, APK final externe ni publication n'est exécuté sans accord explicite, avec une seule sauvegarde miroir `robocopy ... /MIR` après vérifications locales.

137. **Exploration RoyaleAPI et méta locale sans répétition (v2.2.16)** : les idées 431 à 650 sont appliquées une seule fois, sans redoubler les fonctionnalités déjà livrées (présence, IP développeur, audio local, mise à jour interne, outils de sélection). L'exploration des decks, cartes, profils, clans, guerres, arènes, événements et tournois s'appuie sur des données locales de démonstration clairement signalées ; aucun taux d'utilisation, taux de victoire ou statistique officielle n'est inventé ni présenté comme réel sans source vérifiable. Les filtres, classements, matrices, simulateurs et fiches restent lisibles en français, avec entrée et sortie garanties, géométrie fixe préservée et zéro défilement horizontal. Le flux direct démarre à 0 %, progresse sans gel jusqu'à `OK`, et le cycle se termine par des vérifications locales puis une seule sauvegarde miroir, sans push, Render, APK externe ni publication.

138. **Dock structuré des outils et barre d'en-tête protégée (v2.2.16)** : les lanceurs flottants des modules (membre, méta local, finitions et qualité, guerre/arènes/événements, profils/clans, générateur social) sont regroupés dans un dock unique, encadré, aligné et lisible, placé hors du nom « The Golden Beast » et de sa couronne. La barre d'en-tête (audio, recherche, préférences, mode développeur, flux direct) est ordonnée sans chevaucher l'identité protégée. Chaque lanceur garde une entrée et une sortie fiables, la géométrie fixe existante reste inchangée et aucun débordement horizontal n'est introduit.

139. **Exécution séquentielle ordonnée T01-T18, corrections UI chirurgicales et audit Flutter/Android Studio local (v2.2.16)** : les tâches T01 à T18 sont exécutées une par une dans l'ordre strict, sans étape sautée, sans faute de syntaxe et sans conflit d'encodage UTF-8. Le flux direct est actif dès la seconde 0 avec barre de pourcentage continue, sans gel, sans défilement horizontal et sans fermeture avant la validation finale `OK`. Les corrections UI sont chirurgicales : bouton rond bleu, *Meta local* et *Finition et qualité* placés dans des sections/docks dédiés, barre développeur/flux/audio réordonnée pour ne jamais recouvrir le nom « The Golden Beast » ni sa couronne. L'atelier Decks (Constructeur / Sélection cartes), le temps réel (arrivée, départ, IP en vue développeur seulement), l'audio local sans 4G et les outils développeur restent vérifiés sans régression. Un audit local de Flutter et Android Studio (SDK, JDK, plugins, `flutter doctor` si disponible) prépare la bases Android/iOS sans compilation ni publication externe. Tous les contrôles locaux sont exécutés avant une seule sauvegarde miroir `robocopy /MIR` ; aucun `git push`, déploiement Render, build APK final ou publication n'est autorisé sans accord explicite de Youssef.

140. **Garantie anti-décalage et préservation stricte des paramètres validés (Règle n°2) (v2.2.16)** : après la règle n°1 du flux direct dès la seconde 0, aucune nouvelle icône, module, colonne, barre ou test ne doit décaler l'interface existante ni modifier les réglages déjà validés par Youssef (thème, contraste, taille de police, audio, dock, préférences, modes développeur et positions). Les zones critiques (nom « The Golden Beast », couronne, en-tête, dock, colonnes, navigation, paramètres) sont isolées dans des conteneurs stables avec CSS scopé, `contain` quand utile et une hiérarchie `z-index` documentée, sans chevauchement ni défilement horizontal. Chaque cycle se termine par une vérification systématique de non-régression (positions/alignement, paramètres conservés, zéro erreur console, tests locaux verts) puis une seule sauvegarde miroir `robocopy /MIR`, avec rappel explicite qu'aucun `git push`, déploiement Render, build APK/iOS final ni publication n'est effectué sans accord explicite.

141. **Refonte UI qualitative inspiree de RoyaleAPI / Clash Royale et integration des ateliers dans les vraies vues (v2.2.16)** : la boite flottante « Ateliers Locaux » et les boutons flottants parasites sont supprimes de l'interface publique ; chaque fonctionnalite est integree dans sa vue dediee (Analyse/Meta, Decks, Arenes, Profil/Clan, En ligne), tandis que les controles techniques (Finition et qualite, diagnostics, IP privee/publique) restent reserves au Mode developpeur. Le design suit des cartes encadrees, des grilles de 8 cartes alignees, un diagnostic de deck (condition de victoire, sorts, anti-air, anti-tank), un parcours d'arenes par paliers avec cartes debloquees et decks recommandes, une fiche profil/clan structuree et une presence temps reel avec retrait immediat et message de depart horodate. Aucune donnee officielle n'est inventee : les statistiques de meta restent clairement etiquetees demo locale si la source en ligne n'est pas verifiable. La regle 1 (flux direct des la seconde 0) et la regle 2 (zero decalage, parametres et zones critiques preserves) restent prioritaires, avec verification non-regressive puis une seule sauvegarde miroir robocopy /MIR, sans git push, Render ni publication sans accord explicite.


142. **Audit rétrospectif, restaurations et rangement de la zone basse (v2.2.16)** : avant toute modification, la source actuelle et l’historique local sont audités afin de retrouver les fonctionnalités déjà livrées puis disparues, notamment le finder de l’onglet Tournois, puis de les rétablir sans réinventer de règles officielles. La vue « Sélection cartes » doit afficher un contenu réel, lisible et interactif (cartes, filtres, ajout au deck), jamais une zone vide. La zone basse est rangée : « RS Professionnel » est correctement placé et fonctionnel, « Activité : Decks » est retiré du chevauchement parasitaire, et le détecteur de collisions est déplacé hors de la barre utilisateur Decks vers les outils développeur uniquement. Le flux direct reste actif dès la seconde 0 avec barre de pourcentage continue, sans gel, sans défilement horizontal et sans fermeture avant la validation finale `OK`. Aucun décalage n’est introduit : les paramètres, positions et zones critiques validés (titre « The Golden Beast », couronne, barre supérieure, navigation basse) sont préservés. Toutes les vérifications locales sont exécutées avant une seule sauvegarde miroir `robocopy /MIR` ; aucun `git push`, déploiement Render, build APK/iOS final ni publication n’est autorisé sans accord explicite de Youssef.
143. **Audit complet des fichiers, tri des restes et restauration du son local de fin de mise à jour (v2.2.16)** : avant toute modification, les fichiers du projet sont comparés à la sauvegarde miroir et à la documentation pour distinguer les fichiers inutiles ou obsolètes, les suppressions volontaires et les éléments essentiels perdus ou dégradés par une réécriture incomplète. Le son court de fin de mise à jour est restauré sous forme de ressource audio locale embarquée dans les assets/APK, sans téléchargement 4G, avec repli Web Audio, sans modifier les préférences sonores ni décaler la géométrie. Le flux direct reste actif dès la seconde 0 avec barre de pourcentage continue, sans gel ni défilement horizontal et sans fermeture avant la validation finale OK. Les zones critiques (nom « The Golden Beast », couronne, barre supérieure, navigation basse) et les paramètres validés restent strictement inchangés. Les contrôles locaux sont exécutés avant une seule sauvegarde miroir robocopy /MIR ; aucun git push, déploiement Render, build APK/iOS final ou publication n’est autorisé sans accord explicite de Youssef.

144. **Refonte structurée du Mode Constructeur par catégories distinctes et verrouillage local strict (v2.2.16)** : le panneau Constructeur est organisé en catégories claires, séparées et alignées au même niveau (*Composition & Rôles*, *Compteurs & Équilibre*, *Variantes & Échange*), sans mélange haut/bas ni empilement de boutons d’action en double. Une seule barre d’actions cohérente conserve les commandes utiles (*Conserver*, *Copier*, *Vider*, *Annuler* / fermeture) tandis que la séparation avec « Sélection cartes » reste lisible avec libellés sous les icônes. L’esthétique, les marges, l’alignement et la lisibilité sont soignés sans décaler les zones critiques (titre « The Golden Beast », couronne, barre supérieure, navigation basse) ni modifier les paramètres validés. Le flux direct reste actif dès la seconde 0 avec barre de pourcentage continue, sans gel, sans défilement horizontal et sans fermeture avant la validation finale OK. Toutes les vérifications locales sont exécutées avant une seule sauvegarde miroir `robocopy /MIR` ; aucun `git push`, déploiement Render, build APK/iOS final ni publication n’est autorisé sans accord explicite de Youssef.

145. **Barre d'icônes épurée et Radar de Synergie & Équilibre de Deck (v2.2.16)** : l'arrière-plan bleu disgracieux entourant Audio, Paramètres, Mode développeur et Flux direct est supprimé ; ces commandes sont réparties dans une barre sobre, aérée et parfaitement alignée, sans jamais recouvrir le nom « The Golden Beast » ni sa couronne. Un Radar de Synergie & Équilibre de Deck est intégré à l'espace Decks/Constructeur avec quatre axes lisibles (Attaque/Pression, Défense Sol, Défense Air, Sorts/Contrôle) et une suggestion ciblée d'une seule carte lorsqu'un axe est faible, sans inventer de statistiques officielles ni déplacer un élément validé. Le flux direct reste actif dès la seconde 0 avec barre de pourcentage continue, sans gel, sans défilement horizontal et sans fermeture avant la validation finale OK. Les paramètres et zones critiques validés (titre, couronne, barre supérieure, navigation basse) restent strictement inchangés. Toutes les vérifications locales sont exécutées avant une seule sauvegarde miroir `robocopy /MIR` ; aucun `git push`, déploiement Render, build APK/iOS final ni publication n'est autorisé sans accord explicite de Youssef.

146. **Suggestions cliquables multiples et réponse libre dans la discussion (v2.2.20)** : à chaque échange, l'agent présente ses propositions sous forme d'options cochables, sélectionnables plusieurs à la fois, avec la possibilité permanente d'ajouter une réponse personnalisée. Youssef peut cocher toutes les suggestions qui lui conviennent et préciser librement son intention ; l'agent doit reprendre explicitement les suggestions cochées et le texte libre avant d'agir, afin d'éviter toute ambiguïté. Lorsqu'une page web est demandée, elle est ouverte dans le navigateur contrôlé si l'URL est connue ; sinon l'agent demande l'URL exacte via ces suggestions sans inventer d'adresse. Le flux direct reste actif dès la seconde 0 avec barre de pourcentage continue, sans gel, sans défilement horizontal et sans fermeture avant validation finale OK. Les paramètres et zones critiques validés restent inchangés ; tout travail reste local sauf accord explicite de déploiement.

147. **Navigateur Edge personnel prioritaire pour toute tâche web (v2.2.20)** : pour toute recherche, ouverture de page, connexion à un compte (YouTube, GitHub ou autre) ou vérification en ligne, l'agent doit ouvrir et utiliser le navigateur Microsoft Edge personnel de Youssef, jamais son navigateur intégré ou un profil séparé. Les identifiants, mots de passe et jetons ne doivent jamais être demandés, capturés ni stockés ; si une connexion est requise, l'agent ouvre la page dans Edge et attend que Youssef se connecte lui-même. Cette règle est prioritaire et permanente, s'applique à chaque tâche web et reste compatible avec le travail strictement local sauf accord explicite de déploiement.

148. **Distribution GitHub Releases et mise à jour native vérifiée (v2.2.22)** : GitHub Releases est le seul serveur de distribution : l'application ne contrôle aucun serveur privé et ne fait que lire la dernière release publique via `https://api.github.com/repos/<depot>/releases/latest`, exactement comme `updater.py -> check_latest()` sur PC et `UpdateService.checkLatest()` sur Android dans les applications de référence. À chaque publication, l'artefact (`.exe` ou `.apk`), le tag de version (ex. `v4.9.0`) et l'empreinte SHA-256 du champ `digest` sont déposés sur la release. Une release est refusée si sa version n'est pas strictement supérieure à la version locale, si elle est `draft` ou `prerelease` (stable uniquement), si l'URL n'est pas en `https`, si l'asset attendu est absent, si le nom de fichier fourni par le réseau contient un chemin (seul le nom de base est conservé), ou si la taille ou le SHA-256 ne concordent pas après téléchargement. La comparaison de versions comprend `3.8.0 > 3.7.0` et considère une stable plus récente qu'une bêta de même tronc. Sur Android, le téléchargement passe par `DownloadManager` avec barre de progression réelle, écrit d'abord en `.part`, vérifie taille et SHA-256, puis renomme seulement si tout est valide ; l'installation finale passe par `FileProvider` et la confirmation système Android reste obligatoire (aucune installation silencieuse sans root). L'interface affiche une carte « Mises à jour automatiques » avec le statut en temps réel et un bouton « VÉRIFIER LES MISES À JOUR » qui ouvre soit le lien de la dernière release GitHub, soit le téléchargement direct. Le flux direct reste actif dès la seconde 0 avec barre de pourcentage continue, sans gel, sans défilement horizontal et sans fermeture avant validation finale OK. Le point d'accès public `/download/app.apk` est conservé pour compatibilité ; le binaire signé porte le nom `TheGoldenBeast-vX.Y.Z-bN.apk`. Aucun identifiant, mot de passe ou jeton n'est demandé, capturé ou stocké, et l'URL distante du dépôt n'est jamais affichée ni modifiée.

149. **Suggestions permanentes cochables et analyse continue du site (v2.2.22)** : à chaque tâche, l'agent ajoute un bloc de suggestions actionnables, presentees sous forme d'options cochables selectionnables plusieurs a la fois (avec toujours la possibilite d'une reponse libre), axes sur les ameliorations les plus pertinentes et sur l'analyse continue du site : mise a jour native, securite, SEO, organisation GitHub, accessibilite, performance et coherence de l'identite The Golden Beast. Youssef coche celles qu'il retient ; l'agent reprend explicitement chaque suggestion cochee et le texte libre avant d'agir, et les suggestions font partie integrante de la regle pour chaque echange. Dans l'application, ces suggestions sont exposees dans l'interface sous forme de cases a cocher, sans compliquer le parcours de mise a jour ni decompenser les regles 131, 133, 146, 147 et 148. Le flux direct reste actif des la seconde 0 avec barre de pourcentage continue, sans gel, sans devilement horizontal et sans fermeture avant validation finale OK. Aucun identifiant, mot de passe ou jeton n'est demande, capture ou stocke. Obligation permanente en fin de projet : proposer des suggestions professionnelles actionnables sous forme de cases à cocher multiples dans l’application, avec enregistrement local, en plus de la liste présentée à Youssef ; cette obligation s’applique à chaque tâche et à chaque rapport final.

## SOMMAIRE

- A_GARDER.md
- ADMIN_GUIDE.md
- CONFORMITE_MASTERCLASS.md
- CONFORMITE_SPEC1.md
- DEPLOIEMENT.md
- GUIDE_PAS_A_PAS_EN_LIGNE.md
- INSTALLER_APK.md
- MASTER CLASS MD CLASH.md
- PARAMETRES.md
- PLAN_DE_TRAVAIL.md
- README.md
- REPRISE_DE_SESSION.md
- SPEC1.md

---

# DOCUMENT ORIGINAL : A_GARDER.md

# CE QU'IL FAUT GARDER — The Black Beast

## 1. LE PLUS IMPORTANT : le dossier du projet

**Dossier de travail (source) :**
`C:\Users\youssef\Desktop\youssef clash royal api`

**Copie fixe (identique, pour clé USB) :**
`C:\Users\youssef\Desktop\The Black Beast - SAUVEGARDE`

Cette copie contient tout : code, interface, `.env` (token API), `data/` (membres, grades, maintenance, mot de passe admin), documentation et ce mémo. Elle est rafraîchie après chaque modification, toujours au même endroit.

**En cas de panne du PC :**
1. Copier le dossier `The Black Beast - SAUVEGARDE` sur une clé USB.
2. Sur un autre ordinateur, le recopier sur le Bureau.
3. Ouvrir ce dossier comme dossier de travail — tout est là.

---

## 2. Les comptes à connaître (à garder dans un endroit sûr)

| Service | Identifiant | Mot de passe / clé |
|---|---|---|
| GitHub (dépôt **privé** `the-black-beast`) | `yousseftuto14` | compte GitHub |
| Render (hébergement 24 h/24) | `yousseftuto14@gmail.com` | `BlackBeast2026!` |
| Supercell Developer (clé **« The Black Beast Final »**) | compte developer | token dans `.env` et sur Render |
| Console admin de l'application | — | `Liban1998$` |
| Lien permanent | — | `https://the-black-beast.onrender.com/mobile/` |

Le token API ne doit **jamais** être mis dans l'APK ni dans un dépôt public.

---

## 3. Les outils — ce qui dépend de l'ordinateur

**OpenCode** est l'agent avec lequel je travaille : ce n'est **pas** un fichier du projet. C'est installé sur la machine et c'est ce qui me donne les outils (fichiers, navigateur, terminal). Si tu changes d'ordinateur ou de session, il faut :

1. Avoir OpenCode (ou une autre session d'agent) sur cette machine.
2. Ouvrir le dossier du projet comme dossier de travail.
3. Pour que je puisse ouvrir/focaliser les pages et cliquer, l'**extension navigateur browse** doit être installée et appariée dans le navigateur.

Le code, lui, suffit pour reconstruire l'application : Python, Git et Node sont réinstallables facilement.

---

## 4. Ce qui n'est pas important à garder

- `build/`, `dist/`, `ClashIntelligence-v1.1.0.apk`, `*.exe` — versions périmées, à régénérer à la compilation finale.
- Les tunnels temporaires (`loca.lt`, `workslocal`, `trycloudflare.com`) — abandonnés au profit de Render.
- Les fichiers temporaires dans `AppData\Local\Temp\opencode` (outils téléchargés, scripts de diagnostic) — suppressibles.
- Les anciens liens WhatsApp temporaires — remplacés par le lien Render.

---

## 5. Ce que je fais à chaque modification

1. Je modifie le **dossier source** uniquement.
2. Tu vois le résultat dans l'aperçu local — les membres ne voient rien.
3. Je rafraîchis le dossier **SAUVEGARDE** au même emplacement.
4. Je ne publie sur Render que sur ton accord explicite.
5. L'APK n'est compilé qu'à la toute fin, avec l'URL définitive intégrée.

---

# DOCUMENT ORIGINAL : ADMIN_GUIDE.md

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

---

# DOCUMENT ORIGINAL : CONFORMITE_MASTERCLASS.md

# Intégration de `MASTER CLASS MD CLASH.md`

Le design existant est **inchangé** (thème bleu ciel, calligraphie dorée
**The Black Beast**, couronne SVG, icônes officielles, noms français).
La spec Master Class est ajoutée par-dessus, sans casser l'existant.

| Section Master Class | Ce qui est livré | État |
|---|---|---|
| §1 Identité visuelle | Calligraphie dorée, couronne SVG, palette or/bleu ciel, icônes officielles locales, badges de rareté dans le sélecteur | ✅ (palette claire conservée à ta demande) |
| §1 Assets `RoyaleAPI/cr-api-assets` | 186 icônes officielles téléchargées depuis l'API Supercell (123 normales, 45 évolutions, 18 héros) | ✅ (source API équivalente) |
| §1 Sons optionnels | Non implémentés | ⏳ v1.2 |
| §2 Deep Link + QR | `POST /api/deck/deeplink` génère `https://link.clashroyale.com/deck/fr?deck=...`, `GET /api/deck/qr` renvoie le PNG. Bouton + QR affichés sous chaque deck généré | ✅ |
| §2 Cartes Évo/Héros à activer | Note affichée sous le deck | ✅ |
| §3 Tournois gratuits | Onglet « Tournois », création, liste, copie du tag, bouton Rejoindre, épinglage Chef III, lookup officiel `/api/tournaments/lookup/{tag}` | ✅ (flux communautaire local ; recherche globale API non disponible côté Supercell) |
| §4 Salons & DM | 5 salons (`#général`, `#partage-decks`, `#tournois-gratuits`, `#aide-bot`, Messages enregistrés), sélecteur de salon, `dm_to` en base | ✅ |
| §4 Médias & fichiers | Texte, images, vidéos, vocaux, fichiers `.pdf/.zip/.json/...` avec icône 📎 et taille max 12 Mo | ✅ |
| §4 Réponses/transfert/épinglage/mentions | `reply_to` et `pinned` en base + endpoint `/api/online/pin` (Chef II+) | ⚠️ partiel (UI àfinir) |
| §4 Statut « en train d'écrire », ✓✓, WebSockets | Polling 2,5 s à la place des WebSockets | ⏳ v1.2 |
| §4 Archivage 100/200 sans suppression | `is_archived` en base + endpoint `/api/online/archive` (50 derniers archivés) | ✅ (seuil configurable à venir) |
| §5 Bot THE BLACK BEAST GUIDE | Bouton flottant 🤖, manuel en 5 chapitres `GET /api/bot/manual`, commandes `/aide`, `/deck`, `/coffres`, `/tournois`, `/regles` | ✅ |
| §5 Accueil automatique nouveau membre | Non implémenté | ⏳ v1.2 |
| §6 Rôles 0-5 | Table `roles`, `GET /api/online/state` renvoie `level`, endpoint `/api/roles/promote` (admin uniquement), boutons Chef dans l'admin | ✅ (badges visuels à affiner) |
| §6 Protection racine | Accès admin par pseudo, `403` pour les autres, token uniquement dans `.env` serveur | ✅ |
| §7 Architecture backend/frontend | Conservée (couches `api/`, `analysis/`, `builder/`, `online/`, `mobile/www/`) — équivalent fonctionnel au arborescence proposée | ✅ |

## Nouveaux endpoints

- `GET /api/online/channels`
- `GET /api/online/archive?channel=&before=`
- `POST /api/online/pin`
- `POST /api/roles/promote`
- `GET/POST /api/tournaments`, `POST /api/tournaments/{id}/pin`
- `GET /api/tournaments/lookup/{tag}`
- `POST /api/deck/deeplink`, `GET /api/deck/qr?url=...`
- `GET /api/bot/manual`, `POST /api/bot/command`

## Tests

`39 tests pytest` passent, dont les nouveaux tests Master Class (tournois,
deeplink, QR PNG, commandes du bot).

---

# DOCUMENT ORIGINAL : CONFORMITE_SPEC1.md

# Conformité avec SPEC1.md (AGENTS.md)

Projet recalculé à partir de `SPEC1.md`, **sans changer le design actuel**
(thème bleu ciel, calligraphie The Black Beast, couronne SVG, icônes officielles).

| Spec | Exigence | Implémentation | État |
|---|---|---|---|
| §1 | Analyse profil + niveaux + évolutions + deck + battlelog, génération IA/règles | `src/analysis/`, `src/builder/` | ✅ |
| §2 | Connexion API : tag `#QGRJ0CY`, `%23`, Bearer, IP autorisée, rate-limiting | `src/api/client.py` (encodage, 401/403/404/429, retry `Retry-After`) | ✅ |
| §2 | Coût moyen en élixir | `DeckReport.avg_elixir` | ✅ |
| §2 | Équilibre attaque / défense / anti-air / sorts / win condition / cycle | `DeckReport.attack`, `defense`, `balance`, `anti_air`, `spells`, `win_conditions`, `cycle`, `cost_curve` | ✅ |
| §2 | Cartes sous-évoluées / mal adaptées | `DeckReport.underleveled` (plafond = niveau roi + 1, max 16) | ✅ |
| §2 | Battlelog (25 derniers matchs), patterns, matchups, régularité | `BattleReport` : winrate, couronnes, séries, forme, matchups problématiques (API 2026 renvoie 30 combats, tous analysés) | ✅ |
| §2 | Générateur : decks cohérents basés sur cartes/niveaux possédés | `DeckGenerator` (pool = collection, score = niveau + synergies) | ✅ |
| §2 | Verrouiller / exclure des cartes | `--lock` / `--exclude` (CLI), sélecteur visuel (web/APK/Windows), variantes Évolution/Héros | ✅ |
| §2 | Plan de jeu, synergies, faiblesses | `DeckSuggestion.plan`, `synergies`, `weaknesses` | ✅ |
| §3.1 | Client API : erreurs HTTP, cache local, `.env` jamais commité | `src/api/`, `.env`, `.env.example`, `.gitignore` | ✅ |
| §3.2 | Diagnostic structuré JSON + affichage clair | `reporting/formatter.py`, `--json`, écrans Analyse | ✅ |
| §3.3 | Recommandation avec verrouillage + IA explicable | `builder/knowledge_base.py` (125 règles) | ✅ |
| §3.4 | Interface CLI et/ou web/mobile | CLI, web Flask, APK Android, EXE Windows | ✅ |
| §3.5 | README installation / clé API / exécution | `README.md`, `INSTALLER_APK.md`, `PARAMETRES.md`, `ADMIN_GUIDE.md` | ✅ |
| §4 | `/v1/cards`, `/players/{tag}`, `/battlelog` | Tous utilisés, avec adaptation au format 2026 (`items`, `cards`, résultat déduit des couronnes) | ✅ |
| §5 | Séparation API / métier / interface | dossiers `api/`, `analysis/`, `builder/`, `reporting/`, `cli.py`, `web/` | ✅ |
| §5 | Secrets protégés, `.env.example` | ✅ (token réel uniquement dans `.env`, ignoré par Git) | ✅ |
| §5 | Cas limites : tag invalide, 401, 403, 404, 429, historique vide | exceptions typées + messages clairs + tests | ✅ |
| §5 | Étapes incrémentales et tests | 38 tests pytest, 3 apps compilées | ✅ |

## Vérification rapide

```bash
python -m pytest                       # 38 tests
python main.py analyze "#QGRJ0CY"      # diagnostic JSON/console du vrai compte
python main.py decks "#QGRJ0CY" --lock fût_à_gobelins --count 3
```

---

# DOCUMENT ORIGINAL : DEPLOIEMENT.md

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

---

# DOCUMENT ORIGINAL : GUIDE_PAS_A_PAS_EN_LIGNE.md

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

---

# DOCUMENT ORIGINAL : INSTALLER_APK.md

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

---

# DOCUMENT ORIGINAL : MASTER CLASS MD CLASH.md

# MASTERCLASS_THE_BLACK_BEAST.md — Spécification Complète Niveau Studio (RoyaleAPI+ × Telegram × Tournois × Bot Guide)

## 1. Identité Visuelle Royale & Charte Graphique (« THE BLACK BEAST »)

L'interface doit reproduire l'impact visuel, la clarté tactile et le prestige d'un jeu **Supercell / Clash Royale**, tout en conservant l'identité propre de **THE BLACK BEAST** (aucun plagiat de logo ou de marque tierce).

### Signature & Calligraphie Dorée « THE BLACK BEAST »
- **En-tête principal & Bannière de Maintenance** :
  - Titre principal rendu en **calligraphie royale dorée métallisée** (`THE BLACK BEAST`) avec dégradé or (`#FFF3B0` → `#F5C451` → `#B87314`), contour sombre net (`#1A1105`), ombre portée profonde et reflet lumineux subtil animé (shimmer doux non agressif).
  - Typographies : police d'affichage épaisse et héroïque style Clash (`Cinzel Decorative` / `Lilita One` / `Montserrat ExtraBold`) pour les titres, badges et chiffres de trophées ; police ultra-lisible (`Inter` / `Plus Jakarta Sans`) pour les statistiques, le chat et les manuels.
- **Palette de Couleurs Officielle de l'Application** :
  - **Fond Arène Sombre** : `#0A0E17` (fond principal) et `#111827` (panneaux).
  - **Cartes & Tuiles Royales** : `#162033` avec bordure biseautée dorée ou bleue (`1px solid rgba(245, 196, 81, 0.25)`), effet d'élévation au survol (`translateY(-2px)`).
  - **Boutons Tactiles Style Clash Royale** :
    - Bouton Action Principale (ex. *Générer Deck*, *Ouvrir dans Clash Royale*, *Rejoindre Tournoi*) : dégradé **Or Royal** (`#FFD54F` → `#F59E0B`) ou **Bleu Supercell** (`#38BDF8` → `#0284C7`) avec bordure inférieure 3D épaisse (`border-bottom: 4px solid #92400E` ou `#0369A1`) qui s'enfonce au clic (`active:translateY(2px)`).
  - **Couleurs de Rareté des Cartes** :
    - Commune : `#94A3B8` (Bleu-gris acier)
    - Rare : `#FB923C` (Orange cuivre)
    - Épique : `#C084FC` (Violet royal)
    - Légendaire : `#2DD4BF` / Arc-en-ciel irisé
    - Champion : `#FACC15` (Or pur brillant)
    - Évolution : `#E879F9` (Magenta/Violet électrisant avec icône losange Évo)

### Icônes & Assets Officiels Haute Définition
- Intégrer les visuels officiels des cartes (normales + cadres dorés + cadres Évolution), des coffres, des arènes et des badges de clans issus du dépôt open-source **`RoyaleAPI/cr-api-assets`** (stockés localement dans `frontend/assets/cr/` pour un chargement instantané à 0 latence).
- Ajouter un **système de retour sonore optionnel** (activable/désactivable en un clic dans la barre supérieure : clic bouton royal, ouverture coffre, notification message, alerte tournoi).

---

## 2. Ouverture Directe dans Clash Royale (Deep Link + QR Code)

Dès qu'un utilisateur génère un deck (via l'IA, le Deck Builder ou un deck partagé dans le chat/tournoi) :
1. **Bouton « Ouvrir dans Clash Royale »** :
   - Génère automatiquement le lien profond officiel Supercell :
     `https://link.clashroyale.com/deck/fr?deck=ID1;ID2;ID3;ID4;ID5;ID6;ID7;ID8`
     *(où chaque `ID` est l'identifiant numérique officiel à 8 chiffres de la carte : `260000xx` pour les troupes, `270000xx` pour les bâtiments, `280000xx` pour les sorts)*.
   - **Sur téléphone / APK Android** : un tap ouvre directement l'application Clash Royale installée et propose d'importer les 8 cartes dans un emplacement de deck.
   - **Sur PC / Windows** : affiche un bouton de copie directe + génère instantanément un **QR Code haute netteté** à l'écran permettant de scanner avec la caméra du téléphone pour ouvrir le deck immédiatement dans le jeu.
   - Affiche clairement les cartes **Évolution** et **Troupe de Tour** recommandées à activer manuellement après l'import (limitation native du protocole Supercell).

---

## 3. Hub « Tournois Gratuits » (Création Libre & Recherche Temps Réel)

Un onglet dédié bien visible dans la barre principale avec badge doré : **« Tournois Gratuits »**.

### Fonctionnalités du Module Tournois
1. **Exploration des Tournois Gratuits Ouverts (API Officielle + Communauté)** :
   - Interroge l'endpoint officiel `GET https://api.clashroyale.com/v1/tournaments` combiné aux tournois publiés par les membres de l'application.
   - Filtres instantanés : **Gratuits uniquement (0 gemme)**, **Places disponibles**, **Tournois de la communauté THE BLACK BEAST**, **Début imminent**, **Mode de jeu** (Classique, Triple Élixir, Mort Subite, Tirage).
   - Chaque carte de tournoi affiche :
     - Nom du tournoi & Badge
     - Tag officiel (`#XXXXXXXX`) avec bouton **« Copier le Tag »** en 1 clic
     - Compteur de places en direct (`ex. 38 / 50 joueurs`) avec barre de progression
     - Durée restante & Statut (`En préparation`, `En cours`, `Terminé`)
     - Indicateur **Mot de passe** (`Libre d'accès` ou `Protégé — réservé aux membres`)
     - Bouton tactile doré **« Rejoindre le Tournoi »** (affiche la marche à suivre directe + copie automatique du tag pour le coller dans l'onglet Tournois de Clash Royale).
2. **Création Gratuite de Tournoi par les Utilisateurs** :
   - Formulaire simple permettant à tout membre connecté de publier gratuitement son tournoi sur la plateforme :
     - Titre du tournoi, Tag Clash Royale (`#...`), Mot de passe éventuel (masqué jusqu'au clic sur *Rejoindre*), Capacité (`50`, `100`, `200`, `1000`), Heure de début, Règles/Récompenses communautaires.
   - Publication instantanée dans le flux en direct et annonce automatique dans le salon `#tournois` du chat.
   - Les **Chefs (Niveaux 2 à 4)** et l'**Administrateur** peuvent épingler les tournois officiels du clan/communauté en tête de liste.

---

## 4. Messagerie Complète Style Telegram / WhatsApp (Salons, Privé, Fichiers, Vocaux & Archives)

Une messagerie ultra-fluide intégrée latéralement (sur PC) ou en plein écran tactile (sur mobile/APK), pensée avec le confort de **Telegram** et **WhatsApp** :

### Architecture de la Messagerie
- **Conversations multiples** :
  - Salons communautaires thématiques : `#général`, `#partage-decks`, `#tournois-gratuits`, `#aide-bot`.
  - **Messages Privés (DM)** 1-à-1 entre membres, Chefs et Administrateur.
  - **Messages Enregistrés (Cloud Personnel)** : un espace privé propre à chaque utilisateur (façon *Messages enregistrés* de Telegram) pour sauvegarder ses propres decks, fichiers, notes et vocaux.
- **Tous les formats de médias et fichiers supportés** :
  - **Texte riche** : emojis, mentions `@pseudo`, réponses par glissement/clic (citation du message parent), transfert de message vers un autre salon/ami, épinglage en haut du salon.
  - **Notes vocales** : enregistrement microphone avec forme d'onde animée, minuteur, lecture intégrée avec barre de progression et sélecteur de vitesse (`1x`, `1.5x`, `2x`).
  - **Photos & Galeries** : envoi multiple d'images (`JPG`, `PNG`, `WEBP`, `GIF`), aperçu avant envoi avec légende, visionneuse plein écran zoomable (Lightbox).
  - **Vidéos** : lecteur vidéo intégré fluide avec contrôle du volume, plein écran et téléchargement.
  - **Fichiers & Documents (façon Telegram)** : envoi libre de fichiers (`.zip`, `.pdf`, `.txt`, `.json`, `.csv`, `.cfg`, configurations, sauvegardes de decks) avec icône selon l'extension, nom du fichier, taille exacte (`ex. 2.4 Mo`) et bouton de téléchargement direct.
  - **Cartes Interactives Clash Royale dans le Chat** : coller un lien de deck ou un `#TAG` génère automatiquement un encart visuel interactif avec les 8 cartes et le bouton *Ouvrir dans Clash Royale*.
- **Indicateurs de statut en temps réel (WebSockets)** :
  - Statut **En ligne** (pastille verte lumineuse) ou **Vu récemment** (horodatage).
  - Indicateur **« @pseudo est en train d'écrire... »** ou **« enregistre un vocal... »**.
  - Accusés de réception discrets (`✓` envoyé, `✓✓` distribué/lu).
- **Archivage Automatique Intelligent (Seuil 100 ou 200 messages — Zéro Suppression)** :
  - Le fil actif affiche les **100** ou **200** derniers messages (seuil configurable par l'Admin) pour garantir une fluidité parfaite à 60 FPS.
  - Tout message dépassant ce seuil bascule automatiquement dans les **Archives** (`is_archived = true`) sans jamais être supprimé.
  - Bouton **« Charger les archives précédentes ↑ »** + moteur de recherche par mot-clé, auteur ou type (`Vocaux`, `Photos`, `Vidéos`, `Fichiers`, `Decks`).

---

## 5. Le Bot Assistant Intégré : « THE BLACK BEAST GUIDE »

Un assistant intelligent intégré nativement dans l'application (accessible via un bouton flottant doré en bas à droite **et** présent comme membre officiel vérifié `[BOT]` dans la messagerie).

### Rôle & Capacités du Bot
1. **Accueil Automatique des Nouveaux Utilisateurs** :
   - Dès qu'un nouveau membre crée un compte, **THE BLACK BEAST GUIDE** lui envoie un message de bienvenue personnalisé en calligraphie dorée et lui propose une visite guidée interactive en 4 étapes.
2. **Manuel Complet & Interactif de l'Application** :
   - Contient la documentation claire, illustrée et organisée de chaque module de la plateforme :
     - *Chapitre 1* : Lier son `#TAG` Clash Royale et lire ses statistiques + cycle de coffres.
     - *Chapitre 2* : Générer un deck adapté à ses niveaux de cartes et l'ouvrir directement dans Clash Royale.
     - *Chapitre 3* : Créer ou rejoindre un **Tournoi Gratuit**.
     - *Chapitre 4* : Utiliser la messagerie Telegram/WhatsApp (vocaux, fichiers, archives, messages enregistrés).
     - *Chapitre 5* : Comprendre les grades (Membre, Chefs Niveaux 1 à 4, Administrateur).
3. **Commandes Rapides Instantanées (dans le chat ou la barre du Bot)** :
   - `/aide` ou `/manuel` : affiche le sommaire interactif cliquable.
   - `/deck #TAG` : analyse le profil du joueur et génère immédiatement son meilleur deck avec bouton d'ouverture dans Clash Royale.
   - `/coffres #TAG` : affiche ses prochains coffres.
   - `/tournois` : liste les tournois gratuits ouverts à l'instant.
   - `/regles` : affiche les règles de la communauté.

---

## 6. Hiérarchie des Rôles, Visibilité En Ligne & Sécurité Absolue de la Racine

- **Visibilité réciproque** :
  - L'**Administrateur (THE BLACK BEAST)** voit tous les membres et Chefs connectés en temps réel.
  - Les **Membres** et **Chefs** voient également lorsque l'**Administrateur** est en ligne, ainsi que les autres membres actifs.
- **Protection stricte de l'application** :
  - Aucun membre ni Chef (même Niveau 4) ne peut modifier les fichiers racine, le code source, les variables `.env` ou la structure de l'application.
- **Échelle de Promotion (contrôlée uniquement par l'Administrateur)** :
  - **Niveau 0 — Membre** : accès complet aux outils Clash Royale, tournois gratuits, bot manuel et messagerie multimédia.
  - **Niveau 1 — Chef Assistant** : badge Chef I, aide aux nouveaux, signalement prioritaire.
  - **Niveau 2 — Chef Modérateur** : badge Chef II, suppression de messages/médias hors charte, avertissements, mute temporaire.
  - **Niveau 3 — Chef Opérationnel** : badge Chef III, gestion des tournois épinglés, validation des guides/decks, expulsion temporaire de salon.
  - **Niveau 4 — Chef Exécutif** : badge Chef IV, contrôle opérationnel complet de l'animation et de la modération communautaire (sans aucun accès au code source ni aux fichiers racine, et sans pouvoir toucher à l'Administrateur).
  - **Administrateur Suprême** : contrôle total sur tous les niveaux, le mode maintenance (avec bannière dorée personnalisable), les paramètres globaux et l'architecture.

---

## 7. Architecture Technique Complète (Prête Web + Windows EXE + Android APK)

```text
/
├── MASTERCLASS_THE_BLACK_BEAST.md
├── .env.example
├── requirements.txt
├── backend/
│   ├── main.py                  # FastAPI + WebSockets + fichiers statiques + uploads sécurisés
│   ├── config.py                # Variables d'environnement & seuils (archive 100/200)
│   ├── database.py              # SQLAlchemy (Users, Roles, Messages, Archives, Tournaments, SavedDecks)
│   ├── auth.py                  # JWT, bcrypt, guards stricts Admin / Chef 1-4 / Membre
│   ├── clash_api.py             # API officielle Clash Royale (joueurs, coffres, combats, clans, tournois) + cache TTL
│   ├── deck_engine.py           # Moteur IA de recommandation selon niveaux + générateur deep link Clash Royale
│   ├── bot_guide.py             # Moteur du Bot « THE BLACK BEAST GUIDE » (manuel interactif + commandes /...)
│   ├── realtime.py              # Gestionnaire WebSockets (présence, typing, chat, vocaux, fichiers, maintenance)
│   └── routes/
│       ├── auth_routes.py       # Inscription, connexion, profil, liaison #TAG
│       ├── cr_routes.py         # Profil, coffres, combats, deck builder, recommandations IA
│       ├── tournament_routes.py # Tournois gratuits (recherche API + création/rejoindre communauté)
│       ├── chat_routes.py       # Salons, DM, upload photos/vidéos/vocaux/fichiers, archivage auto, recherche
│       ├── bot_routes.py        # Manuel structuré & commandes du Bot THE BLACK BEAST GUIDE
│       └── admin_routes.py      # Promotions Niveaux 1-4, mode maintenance calligraphie or, supervision
└── frontend/
    ├── index.html               # Interface SPA royale responsive (Desktop + Mobile + APK/EXE)
    ├── assets/
    │   ├── cr/                  # Icônes officielles cartes, coffres, arènes, badges (cr-api-assets)
    │   └── sounds/              # Effets sonores royaux optionnels (clic, notification, coffre)
    ├── css/
    │   └── royal_theme.css      # Design Clash Royale+, calligraphie dorée THE BLACK BEAST, boutons 3D
    └── js/
        ├── config.js            # URL API/WS centralisée (compatible Capacitor APK & Tauri EXE)
        ├── sound.js             # Gestionnaire audio tactile optionnel
        ├── auth.js              # Connexion, rôles, badges Chef 1-4, liste membres en ligne
        ├── clash.js             # Explorateur joueur, coffres, combats, Deck Builder + Deep Link & QR Code
        ├── tournaments.js       # Hub Tournois Gratuits (créer, filtrer, copier tag, rejoindre)
        ├── chat.js              # Messagerie style Telegram/WhatsApp (vocaux, fichiers, médias, archives)
        ├── bot_guide.js         # Interface flottante + salon du Bot THE BLACK BEAST GUIDE & Manuel
        └── admin.js             # Panneau Administrateur & contrôle maintenance en direct

---

# DOCUMENT ORIGINAL : PARAMETRES.md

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

---

# DOCUMENT ORIGINAL : PLAN_DE_TRAVAIL.md

# PLAN DE TRAVAIL — Clash Intelligence by The Black Beast

> Application compagnon Clash Royale : analyse de compte, générateur de decks,
> communauté en ligne, messagerie avec photos / vidéos / notes vocales.
> Version actuelle : **1.0.0** (build 1).

---

## 🎯 Vision

Une application mobile premium qui ressemble à l'univers Clash Royale (or,
pourpre, diagonales, couronne) mais avec une identité propre :

**The Black Beast** — calligraphie dorée en en-tête, splash animé,
signature dans l'écran « À propos » avec les réseaux sociaux.

---

## ✅ Version 1.0.0 — LIVRÉE

| Module | État | Fichiers |
|---|---|---|
| Client API officiel + cache + erreurs | ✅ | `src/api/` |
| Normalisation des données (format 2026) | ✅ | `src/models/schemas.py` |
| Audit du deck + battlelog | ✅ | `src/analysis/` |
| Générateur de decks (lock/exclude/stratégie) | ✅ | `src/builder/` |
| Interface web desktop | ✅ | `src/web/app.py` |
| Application Windows (EXE) | ✅ | `desktop/clash_intelligence.py`, `dist/ClashIntelligence.exe` |
| CLI + lanceur Windows | ✅ | `main.py`, `LANCER.bat` |
| App mobile (interface premium) | ✅ | `mobile/www/` |
| Moteur JavaScript embarqué | ✅ | `mobile/www/js/engine.js` |
| Projet Android WebView + pont natif | ✅ | `mobile/android/` |
| Serveur communauté (présence/chat/médias) | ✅ | `src/online/online_app.py` |
| Mode maintenance + manifeste de version | ✅ | `mobile/www/version.json`, `/api/maintenance` |
| Identité visuelle + calligraphie + réseaux | ✅ | `mobile/www/css/app.css`, écran « À propos » |
| Tests automatisés (37) | ✅ | `tests/` |

### Fonctions de la v1 dans l'APK
- Splash animé avec couronne et signature calligraphiée.
- Navigation basse : Accueil / Analyse / Decks / En ligne / À propos.
- **Accueil** : trophées, winrate, collection, top 3 des matchups.
- **Analyse** : score / grade, composition, forces, faiblesses, recommandations IA,
  battlelog. Mode démo (intégré) ou mode en ligne (API officielle via le pont natif).
- **Decks** : 3 decks générés avec cartes, plan de jeu, synergies et faiblesses.
- **En ligne** : membres connectés, messagerie texte, **photos**, **vidéos**,
  **notes vocales** (Micro + MediaRecorder).
- **À propos** : biographie, sources/bibliographie, WhatsApp, TikTok, YouTube,
  paramètres (serveur communauté + token API).

---

## 🔧 Formulaire de mise à jour (comme Clash Royale)

Le mode maintenance est **piloté par le serveur** : l'application le lit au
démarrage (`mobile/www/version.json` ou `/api/version` via le pont natif).
Quand il est actif, l'APK affiche l'écran « Maintenance en cours » avec le
numéro de version, exactement comme un serveur de jeu en pause.

### Procédure à chaque modification
1. Modifier le code (Python et/ou `mobile/www/`).
2. Incrémenter `version` + `build` dans `mobile/www/version.json`
   et `versionName` / `versionCode` dans `mobile/android/app/build.gradle`.
3. Activer la maintenance :
   ```bash
   python -c "import requests; requests.post('http://127.0.0.1:5001/api/maintenance', json={'maintenance': True, 'message': 'Mise à jour en cours'})"
   ```
4. Régénérer les données de l'app :
   ```bash
   python scripts/export_mobile_data.py
   ```
5. Recompiler l'APK (voir `README.md`, section Android).
6. Mettre à jour l'APK sur le serveur de distribution.
7. Désactiver la maintenance :
   ```bash
   python -c "import requests; requests.post('http://127.0.0.1:5001/api/maintenance', json={'maintenance': False})"
   ```

---

## 📝 Demandes en attente (à faire plus tard, pas dans la v1.1.0)

Demandées par Youssef, **à ne pas implémenter pour l'instant** :

1. **Images des cartes dans l'analyse** : dans l'écran « Analyse », afficher les
   vraies miniatures des cartes du deck (comme dans le générateur), et pas
   seulement les noms en texte.
2. **Noms de cartes en français, comme dans le jeu** : remplacer les noms
   anglais de l'API par les équivalents français, par exemple :
   - Hog Rider → **Cochon**
   - Dark Prince → **Prince Ténèbre**
   - Electro Wizard → **Électromagicien** (pas « Electro Wizard »)
   - et ainsi pour toutes les cartes.

Ces améliorations sont prévues pour la **v1.2**.

---

## 🚀 Feuille de route

### v1.1 — Finitions visuelles
- Animations de transition entre écrans, cartes en 3D, sons de interface.
- Avatar personnalisé (couronne / bannières) et thèmes (Or / Pourpre / Noir).
- Miniatures de cartes officielles chargées depuis les `iconUrls` de l'API.

### v1.2 — Communauté avancée
- Réactions aux messages, statuts « en ligne », notifications push.
- Salons (général, decks, entraînement), modération.
- Compression vidéo côté client et limite de durée.

### v2.0 — Intelligence améliorée
- Scoring de méta à partir des battlelogs de la communauté.
- Historique des decks recommandés et taux de victoire suivi.
- Comparateur de decks (force / faiblesse / matchups).

### v2.1 — Multijoueur & comptes
- Comptes utilisateurs, amis, classement entre amis.
- Partage de decks en un clic dans le chat.

### v3.0 — Plateforme
- Hébergement cloud, base de données PostgreSQL, stockage médias objet.
- Tableau de bord admin (maintenance, versions, statistiques).
- Distribution Play Store.

---

## 🌐 Mise en ligne (pour que les amis se connectent)

1. Lance le serveur communauté :
   ```bash
   python server_communaute.py     # écoute sur 0.0.0.0:5001
   ```
2. Pour un test sur le même Wi-Fi : dans l'APK, « À propos → Paramètres →
   Serveur communauté », remplace `127.0.0.1` par l'IP locale du PC
   (ex. `http://192.168.1.20:5001`).
3. Pour Internet : déploie `src/online/online_app.py` sur un hébergeur Python
   (Render, Railway, VPS…) et indique l'URL publique dans l'application.
4. Le token API est lié à une **IP autorisée** : si le téléphone utilise une
   autre IP que le PC, ajoute-la à la clé sur developer.clashroyale.com,
   ou laisse le mode démo activé.

---

## 📞 Identité & réseaux

- **Créateur** : The Black Beast
- **WhatsApp** : +961 71 291 856 → https://wa.me/96171291856
- **TikTok** : @youuseftuto14 → https://www.tiktok.com/@youuseftuto14
- **YouTube** : @yousefnetcom → https://www.youtube.com/@yousefnetcom

> Si un lien ne correspond pas exactement à ton profil, envoie-moi le lien
> complet et je le corrige dans `mobile/www/index.html`.

---

## 📦 Livrable final

- Application Windows : `dist/ClashIntelligence.exe` (17 Mo, autonome)
- APK installable : `ClashIntelligence-v1.0.0.apk`
- Code source versionné, scripts de régénération des données,
  procédure de maintenance et feuille de route pour les versions suivantes.

---

# DOCUMENT ORIGINAL : README.md

# Clash Royale — AI Deck Builder & Account Analyzer

Application compagnon qui analyse un compte Clash Royale via l'API officielle
(deck actuel, niveaux, évolutions, battlelog) et génère des decks optimisés
avec explications stratégiques.

> Le « moteur IA » est un **système de règles explicites** (rôles, archétypes,
> synergies, faiblesses) : chaque recommandation est traçable et facile à
> enrichir. Aucun modèle extern coûteux n'est nécessaire.

---

## 1. Architecture

Les couches sont strictement séparées :

```
clash-royale-ai/
├── main.py                    # point d'entrée CLI
├── src/
│   ├── config.py              # variables d'environnement / .env
│   ├── api/                   # ACCÈS API (aucune logique métier)
│   │   ├── client.py          #   HTTP, Bearer, erreurs, retry, cache
│   │   ├── cache.py           #   cache JSON local avec TTL
│   │   ├── exceptions.py      #   erreurs typées
│   │   ├── sample_data.py     #   données fictives (mode hors ligne)
│   │   └── mock_client.py     #   client interchangeable pour les tests
│   ├── models/schemas.py      # normalisation des payloads API
│   ├── analysis/              # LOGIQUE MÉTIER
│   │   ├── deck_analyzer.py   #   audit du deck actuel
│   │   └── battle_analyzer.py #   analyse du battlelog
│   ├── builder/               # LOGIQUE MÉTIER
│   │   ├── knowledge_base.py  #   règles sur les cartes
│   │   └── deck_generator.py  #   génération + explications
│   ├── reporting/formatter.py # mise en forme JSON / console
│   ├── cli.py                 # INTERFACE CLI
│   └── web/app.py             # INTERFACE WEB (Flask, optionnelle)
├── tests/                     # tests unitaires (pytest)
├── .env.example               # modèle de configuration (versionné)
├── .gitignore                 # exclut .env et le cache
└── requirements.txt
```

---

## 2. Installation

```bash
# Python 3.10+ recommandé
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate

python -m pip install -r requirements.txt
```

---

## 3. Configuration de la clé API

1. Créez un compte sur <https://developer.clashroyale.com>.
2. Générez une **clé API** et ajoutez votre **IP publique** à la liste des IP
   autorisées (l'API refuse toute IP non déclarée avec un HTTP 403).
3. Copiez le modèle de configuration :

   ```bash
   copy .env.example .env          # Windows
   cp .env.example .env            # macOS / Linux
   ```

4. Renseignez `.env` :

   ```ini
   CR_API_TOKEN=votre_token_ici
   CR_API_BASE_URL=https://api.clashroyale.com/v1
   CR_TIMEOUT=10
   CR_MAX_RETRIES=3
   CR_CACHE_ENABLED=true
   CR_CACHE_DIR=.cache
   CR_CACHE_TTL=3600
   ```

`.env` est **ignoré par Git** : ne le commitez jamais. Vérifiez la configuration :

```bash
python main.py config
```

### Mode hors ligne

Aucun token ? Ajoutez `--offline` : l'application utilise un jeu de données
fictif réaliste qui reproduit le format de l'API.

```bash
python main.py --offline config
python main.py --offline cards
```

---

## 4. Lancement rapide sur Windows

Double-cliquez sur **`LANCER.bat`** : un menu permet d'analyser un compte,
générer des decks, ouvrir l'interface web, régénérer les rapports, lancer
les tests ou vider le cache — sans taper de commande.

Les rapports de démonstration sont déjà générés dans `sorties/` :
`rapport_analyse.txt`, `diagnostic.json`, `decks_proposes.txt`, `decks.json`.
Pour les régénérer : `python generer_rapports.py`.

**Application Windows :** double-clique sur `LANCER_WINDOWS.bat` (interface
Tkinter au style Clash Royale) ou lance directement
`dist\ClashIntelligence.exe` (17 Mo, autonome). Pour régénérer l'exécutable
après une modification : `desktop\build_exe.bat`.

---

## 5. Utilisation (CLI)

### Analyser un compte

```bash
python main.py --offline analyze "#QGRJ0CY"
python main.py analyze "#QGRJ0CY" --json > diagnostic.json
```

L'audit retourne : coût moyen et courbe d'élixir, rôles (win condition, sorts,
anti-air, bâtiments), cartes sous-évoluées, synergies, score/grade, et analyse
du battlelog (winrate, couronnes, séries, matchups problématiques).

### Générer des decks

```bash
# 3 decks basés sur les cartes possédées
python main.py --offline decks "#QGRJ0CY"

# Forcer Hog Rider, exclure Sparky, viser le cycle
python main.py --offline decks "#QGRJ0CY" --lock hog_rider --exclude sparky --strategy cycle --count 3

# Sortie JSON pour un autre outil
python main.py --offline decks "#QGRJ0CY" --lock hog_rider --json
```

Les noms de cartes sont acceptés en clé `snake_case` (`hog_rider`) ou en nom
complet (`"Hog Rider"`). Chaque deck proposé contient 8 cartes possédées,
au moins une win condition, des sorts et une couverture anti-air, et est
accompagné d'un plan de jeu, de synergies et de faiblesses.

### Gérer le cache

```bash
python main.py cache
python main.py cache --clear
```

---

## 6. Application mobile (APK)

L'application Android est un projet WebView autonome dont l'interface se
trouve dans `mobile/www/` (HTML/CSS/JS) et le wrapper natif dans
`mobile/android/`. Elle inclut : splash animé avec la calligraphie
**The Black Beast**, audit du compte, générateur de decks, espace
communauté (membres connectés + messages texte/photos/vidéos/notes vocales),
mode maintenance et écran « À propos » avec les réseaux du créateur.

- Aperçu sur PC : `python server_communaute.py` puis http://127.0.0.1:5001/mobile/
- APK généré : `mobile/android/app/build/outputs/apk/release/app-release.apk`
- Régénérer les données intégrées après modification : `python scripts/export_mobile_data.py`
- Procédure complète de mise à jour / maintenance : `PLAN_DE_TRAVAIL.md`

Le token API et l'URL du serveur communauté se saisissent dans l'application
(écran « À propos → Paramètres ») et sont conservés sur l'appareil. Pour le
mode en ligne, l'IP utilisée par le téléphone doit être autorisée sur la clé
API (sinon rester en mode démo).

---

## 7. Interface web (optionnelle)

```bash
python -m flask --app src.web.app run
# ou
python src/web/app.py
```

Ouvrez <http://127.0.0.1:5000>. Le formulaire permet d'analyser un compte et
de générer des decks (cases « mode hors ligne » incluse). Deux endpoints JSON
sont également disponibles :

- `POST /api/analyze` — corps `{"tag": "#QGRJ0CY", "offline": false}`
- `POST /api/decks` — corps `{"tag": "#QGRJ0CY", "lock": ["hog_rider"],
  "exclude": [], "count": 3, "strategy": "cycle", "offline": false}`

---

## 8. Tests

```bash
python -m pytest -q
```

Les tests couvrent le cache, la normalisation des modèles, la gestion des
erreurs HTTP, les deux analyseurs, le générateur (contraintes de verrouillage
et d'exclusion) et le CLI en mode hors ligne.

---

## 9. Cas limites pris en charge

| Situation | Comportement |
|---|---|
| Tag mal formé | `InvalidTagError` (validation `^#[0-9A-Z]{3,12}$`) |
| Joueur introuvable (404) | `PlayerNotFoundError` avec message clair |
| Token invalide (401) | `AuthenticationError` |
| IP non autorisée (403) | `ForbiddenIPError` (indique le portail développeur) |
| Limite de requêtes (429) | retry avec `Retry-After`, puis `RateLimitError` |
| Erreur serveur (5xx) / réseau | retry exponentiel puis `APIError` / `NetworkError` |
| Historique vide | diagnostic « aucun combat » au lieu d'une erreur |
| Cache corrompu | ignoré silencieusement, requête réseau effectuée |
| Carte verrouillée non possédée | avertissement dans le deck généré |
| Trop peu de cartes possédées | `ValueError` explicite |

---

## 10. Limites et pistes d'amélioration

- L'API renvoie désormais `/v1/cards` sous la forme `{"items": [...]}` avec un
  champ `elixirCost`. Le client gère automatiquement les deux formats et les
  coûts officiels remplacent ceux de la base de règles quand ils sont
  disponibles. La base locale (`knowledge_base.py`) sert de repli et apporte
  les rôles/synergies.
- Les analyses sont heuristiques et ne remplacent pas un entraînement sur de
  grandes quantités de matchs. La structure permet d'ajouter un modèle ML
  derrière `analysis/` sans toucher à l'API ni aux interfaces.
- Respectez le rate-limiting de l'API et ne partagez jamais votre token.

---

# DOCUMENT ORIGINAL : REPRISE_DE_SESSION.md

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
- Le dépôt GitHub est **privé** : personne ne peut voir, copier ou compiler le code. Render y accède via l'application GitHub installée sur le compte (déploiement vérifié après mise en privé).
- Clé API Supercell utilisée en ligne : **« The Black Beast Final »**, créée avec les IP autorisées `194.246.88.51` (PC) et `74.220.51.139` (sortie Render). L'analyse en temps réel fonctionne (vérifié avec le compte `#QGRJ0CY`).
- Les clés API Supercell ne sont pas modifiables : il faut en créer une nouvelle si l'IP de l'hébergeur change. Diagnostic disponible sur `/api/debug/ip` et `/api/debug/token` (jamais le token, seulement son identifiant).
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

---

# DOCUMENT ORIGINAL : SPEC1.md

# AGENTS.md — Clash Royale AI Deck Builder & Account Analyzer

## 1. Objectif du projet
Construire une application compagnon intelligente pour Clash Royale capable d'analyser le profil d'un joueur, le niveau de ses cartes, ses évolutions disponibles, son deck actuel et l'historique de ses combats récents via l'API officielle Clash Royale, puis de générer des decks optimisés et des conseils stratégiques via un moteur d'IA / règles de synergie.

## 2. Ce que fait le logiciel (Principe)
- **Connexion API** : récupère les données d'un joueur à partir de son `playerTag` (ex. `#QGRJ0CY` en encodant `#` en `%23`) avec un token d'authentification Bearer depuis `developer.clashroyale.com` (en respectant la liste d'IP autorisées et le rate-limiting).
- **Audit du compte & du deck actuel** :
  - Calcule le coût moyen en élixir, l'équilibre attaque / défense / anti-air / sorts / win condition / cycle.
  - Identifie les cartes sous-évoluées ou mal adaptées à la progression du compte.
  - Analyse le `battlelog` (25 derniers matchs) pour repérer les patterns de victoires/défaites, les types de decks adverses problématiques et la régularité.
- **Générateur de decks IA** :
  - Propose plusieurs decks cohérents basés en priorité sur les cartes et niveaux possédés par le joueur.
  - Permet de verrouiller des cartes obligatoires (ex. une win condition ou une carte favorite) et d'exclure certaines cartes.
  - Explique brièvement le plan de jeu, les synergies clés et les faiblesses de chaque deck proposé.

## 3. Résultat attendu (La fin / Livrable)
Un projet propre, modulaire et fonctionnel comprenant :
1. Un module client API Clash Royale gérant les erreurs HTTP, le cache local et les variables d'environnement (`.env`, jamais commité).
2. Un moteur d'analyse de compte et de deck retournant un diagnostic structuré (JSON + affichage clair).
3. Un module de recommandation/génération de decks avec option de verrouillage de cartes et analyse IA.
4. Une interface utilisable (CLI et/ou application web/mobile selon la stack choisie) permettant de saisir un tag joueur, lancer l'analyse et consulter les decks générés.
5. Un `README.md` expliquant l'installation, la configuration de la clé API et l'exécution étape par étape.

## 4. Endpoints principaux de l'API officielle à exploiter
- `GET /v1/cards` : catalogue complet des cartes et évolutions.
- `GET /v1/players/{playerTag}` : trophées, niveau, arène, clan, deck actuel et collection de cartes avec niveaux/évolutions.
- `GET /v1/players/{playerTag}/battlelog` : historique récent des combats pour analyser le style de jeu et les matchups.

## 5. Règles de travail pour l'agent OpenCode
- Toujours séparer la couche accès API, la logique métier (analyse & deck building) et l'interface.
- Protéger les clés API via `.env` et fournir un `.env.example`.
- Gérer proprement les cas limites (tag introuvable, clé invalide, IP non autorisée, limite de requêtes, historique vide).
- Procéder par étapes incrémentales et tester chaque module avant de passer au suivant.


---

# DOSSIER GOOGLE PLAY STORE — EN ATTENTE

Statut : **préparé mais jamais publié**. Publication future uniquement après accord explicite de l'utilisateur et paiement des 25 USD du compte développeur.

## Compte et identité
- Compte Google : `youseftuto14@gmail.com`
- Nom développeur à utiliser : **The Black Beast**
- URL de la politique de confidentialité (après déploiement) : `https://the-black-beast.onrender.com/privacy/`
- Fichier source de la politique : `mobile/www/privacy/index.html`

## Ce qui est déjà prêt
- `scripts/build_aab.ps1` : génère `TheBlackBeast-vX.aab`, bundle signé exigé par le Play Store. Aucune publication automatique.
- Signature release avec la clé officielle `mobile/android/app/blackbeast-release.jks` (alias `blackbeast`).
- Permissions minimales : Internet, état du réseau, microphone (notes vocales), notifications système.
- Fonctions natives ajoutées pour ne pas être un simple habillage de site : notifications Android, démarrage hors ligne avec assets embarqués, reconnectivité via « Réessayer en ligne », passerelle native `notify`, `goOnline`, `goOffline`.
- Politique de confidentialité en français, accessible depuis l'onglet « À propos » du mobile et à l'URL `/privacy/`.

## Fiche de présentation suggérée (français)
- Titre : The Black Beast — Compagnon Clash Royale
- Catégorie : Sports / Jeux vidéo (à confirmer selon la console)
- Court : « Analyse de compte, decks IA, clan et tournois pour les joueurs Clash Royale. »
- Complet : « The Black Beast réunit un analyseur de compte, un générateur de decks, un guide de stratégies, un clan avec messagerie modérée et des tournois. Fonctionne hors ligne avec les données enregistrées et affiche des notifications natives pour les nouveaux messages. »
- Contact support : WhatsApp +961 71 291 856.

## Étapes restantes (à faire par l'utilisateur puis avec l'assistant)
1. Créer/vérifier le compte développeur Google et payer les 25 USD.
2. Activer la signature d'application Google (Play App Signing) : téléverser la clé d'upload ou conserver la clé existante selon le choix retenu.
3. Téléverser l'AAB généré par `scripts/build_aab.ps1`.
4. Remplir le formulaire « Sécurité des données » : pseudo, messages, médias, présence, tag analysé ; finalité communautaire ; pas de publicité ni de revente.
5. Fournir la politique de confidentialité (URL ci-dessus) et au moins quelques captures d'écran.
6. Envoyer en révision, puis publier après validation Google.
7. Une fois publié, le lien d'installation propre au Play Store remplace le sideload et supprime l'avertissement Android « fichier dangereux ».

## Risque à surveiller
Google refuse les applications qui sont uniquement une WebView d'un site. Les fonctions natives ajoutées (notifications, hors ligne, passerelle native) réduisent ce risque. Si la revue demande plus de native, prévoir : widget d'accueil, notifications enrichies, stockage local des decks favoris.

## Règle
Ne jamais lancer la publication, même technique, sans que l'utilisateur dise explicitement qu'il a payé et qu'il autorise la mise en ligne.


---

# PROMPT DE REPRISE — NOUVELLE SESSION OPENCODE

Copier ce bloc dans une nouvelle session OpenCode ouverte dans
`C:\Users\youssef\Desktop\youssef clash royal api` :

> Tu reprends le projet **The Black Beast** (Clash Royale API). Lis d'abord
> `DOCUMENTATION_TOTALE.md`, en particulier la section
> « PETITS DÉTAILS À TOUJOURS RESPECTER » et ce prompt de reprise. Applique
> TOUTES les règles sans qu'on ait à les redire.
>
> Identité : marque exacte « The Black Beast », bleu ciel clair et calligraphie
> or, noms de cartes en français. Tag `#QGRJ0CY`.
>
> À chaque modification, dans cet ordre :
> 1. Incrémenter version/build via `python scripts\publish_release.py <version> "note1" ...`.
> 2. Mettre à jour `data/developer_notes.json` ET `deploy_ready/data/developer_notes.json`
>    avec le nouveau titre/version AVANT de pousser.
> 3. Tester (`node --check`, `python -m pytest` — 39 tests attendus).
> 4. Sauvegarder : `robocopy <source> "C:\Users\youssef\Desktop\The Black Beast - SAUVEGARDE" /MIR`.
> 5. Recompiler l'APK (`scripts\build_apk.ps1`), remplacer l'APK du QR dans
>    `deploy_ready/downloads/app.apk`, retirer les anciens APK.
> 6. Synchroniser `deploy_ready`, `git add -A` (+ `git add -f downloads/app.apk`),
>    commit et push sur `origin main`.
> 7. Vérifier que local et Render renvoient la MÊME version :
>    `/api/version`, notes du jour, APK servi en 200.
> 8. Publier les notes via `/api/dev/unlock` (code développeur) puis
>    `POST /api/developer/notes` avec le jeton `X-Admin-Token`.
> 9. Ouvrir/focaliser UNE SEULE page navigateur et montrer le résultat.
> 10. Terminer par un résumé : changements, vérifications, sauvegarde ✅/❌,
>     version déployée, et une suggestion d'amélioration.
>
> Règles fortes : jamais déployer sans accord (accord déjà donné pour le
> déploiement continu) ; le mode développeur est propriétaire-only avec code
> `Liban1998$` ; maintenance automatique à l'activité avec extinction après
> inactivité ; membres limités à la messagerie pendant la maintenance ; grades
> max Chef IV ; thèmes personnels par appareil ; Android via APK, iPhone via
> PWA (pas de DMG/IPA sans compte Apple) ; aucune donnée personnelle dans les
> notes membres ; token API jamais dans l'APK ni le dépôt.
>
> Version courante : voir le champ « Version courante » en tête de cette MD.

---

# DOCUMENT AJOUTÉ : CAHIER_DES_CHARGES.md (27 novembre 2026)

Cahier des charges « Esprit Clash Royale, architecture saine » créé à la racine du projet. Il s'appuie sur le site officiel observé en direct (article « Crown Series! » du 25/11/2026 : Duels best-of-3, Duel Deck 4 decks de 8 cartes sans carte répétée, Deck Wizard, 13 ligues, plafonds de niveau 11 à 16, tournois 72 h, classement avec départages) et sur les règles permanentes du projet.

Il corrige une divergence importante : **la documentation décrivait FastAPI/WebSocket alors que le code réel est Flask 3 + Gunicorn, front vanilla, SQLite + JSON et polling HTTP 2,5 s**. Il fixe comme cible : source de vérité durable avec repli, contrat d'API typé, bus temps réel introduit sans couper le polling, RBAC côté serveur, ajouts par étapes sans réorganisation (leçon Session 13).

État réel consigné dans le cahier : 8 fichiers de tests / 40 tests collectés (au lieu de 39 annoncés), version `version.json` 2.1.6/build 84 et `build.gradle` versionCode 75 à réconcilier avec la version annoncée 2.1.12/build 94 et les APK présents. Aucune modification de code, aucune montée de version et aucun déploiement n'ont été effectués pour ce document.

---

# REGLE 112 — Contexte Ollama local et second modele OpenCode (27 novembre 2026)

- Le travail local avec `mimo-local:latest` doit utiliser `mimo-local-16k:latest` (fenetre `num_ctx 16384`) pour eviter l'erreur "exceeds the available context size (4096 tokens)". Source reproductible : `scripts/Modelfile.mimo-local-16k`, reconstruit avec `ollama create mimo-local-16k:latest -f scripts/Modelfile.mimo-local-16k`.
- Si la RAM limite, descendre prudemment a `num_ctx 8192`, reconstruire et mettre a jour `DOCUMENTATION_SUIVI_AGENT.md` et `data/agent_suivi.json`.
- OpenCode V2 decouvre Ollama automatiquement : ne pas ajouter de `providers.ollama` ou de `model` global dans `~/.config/opencode/opencode.json`. Le modele local reste un second modele choisi via `/models` → Ollama → `ollama/mimo-local-16k:latest`.
- Toute modification locale est enregistree dans `DOCUMENTATION_SUIVI_AGENT.md`, `data/agent_suivi.json` (append-only), `MEMOIRE_CONVERSATIONS.md` (append-only), `mobile/www/travail_live.json` et miroiree dans `deploy_ready`. Aucun secret ni note membre n'est modifie par ces regles d'outillage.


---

# REGLE 113 — Polissage UI locale et architecture native (27 novembre 2026)

- Bandeau de maintenance : deux `@keyframes maintGlow` se masquaient ; l'animation de opacite est desormais `maintFade` et le pill ETA est aligne (`inline-flex`, centrage sur petits ecrans). Le bandeau est ancre sous la barre superieure.
- Accueil : `.hero-label` est `inline-block` avec soulignement aligne sous le texte, et les cartes de statistiques ont une hauteur minimale et un centrage stable.
- Decks : les champs « Cartes a conserver / ecarter » sont repliables (ids JS conserves), le select « Strategie » affiche une explication issue de `STRATEGY_GUIDE`, et la boite centrale du deck a une hauteur reservee avec un ancrage adaptatif au bandeau (`body.maint-visible`).
- Responsive : ajustements phone (<=480 px), tablette (720-1099 px) et desktop (>=1100 px) pour navigation basse et cartes de statistiques.
- Android : `mobile/android/architecture/` contient un scaffold natif **hors source sets Gradle** (core/data/sync/ui/bridge). Rien n'est compile, signe ou publie ; voir `README.md` et `MIGRATION_PHASES.md`. Aucun `git push`, aucun deploiement Render.
- Ce travail reste strictement local : le miroir `deploy_ready` n'est pas resynchronise tant que la publication n'est pas autorisee.

---

# REGLE 114 — Synchronisation automatique versionCode / build (27 novembre 2026)

- `scripts/build_apk.ps1` lit `mobile/www/version.json` au demarrage et ecrit `build` dans `versionCode` de `mobile/android/app/build.gradle` avant toute etape Gradle. Le controle « build superieur au precedent » (`data/last_apk_build.json`) reste obligatoire pour une vraie compilation ; seul le `-DryRun` le ignore.
- `powershell -ExecutionPolicy Bypass -File scripts\build_apk.ps1 -DryRun` verifie la propagation et s'arrete avant telechargement d'outils, compilation et signature. Ecriture sans BOM, `.gitignore` et secrets intacts.
- Etat courant : `versionCode 99` = `build 99` (2.2.14). La derive 90/99 est eliminatee ; aucun APK n'est compile, signe ou publie, aucun `git push` ni deploiement Render. `deploy_ready` n'est pas resynchronise en mode local.

---

# REGLE 115 — Maintenance et synchronisation d'etat durcies (27 novembre 2026)

- Source de verite maintenance : `data/maintenance.json` (lu a chaque appel). Les routes `/api/maintenance`, `/api/version` et `/api/online/state` exposent la meme payload complete via `_maintenance_payload()` (`maintenance`, `full`, `message`, `started_at`, `estimate_minutes`, `tasks`, `updated_at`, `eta_seconds`). Le booléen `maintenance` reste present pour compatibilite.
- `after_request` force `Cache-Control: no-store, max-age=0` sur `/api/*`, `/health` et `/mobile/version.json`. Le service worker ignore `/api/` et `/health` : aucun etat serveur perime ne peut etre servi depuis le cache. Les images de cartes restent en cache-first.
- `/health` expose maintenant `version`, `build`, `noticeId`, `maintenance` et `dbOk` : un controle de drift est possible sans endpoint supplementaire.
- `mobile/www/js/app.js` : checks de version et de maintenance unifies et proteges contre les chevauchements ; resynchronisation sur `visibilitychange`, `focus` et `online` ; `poll()` applique directement `maintenanceState` (plus de reapplication d'un ancien payload) ; le verrouillage plein ecran est idempotent ; un message de maintenance personnalise n'est plus ecrase par le texte de marque.
- `scripts/export_mobile_data.py` lit `mobile/www/version.json` au lieu du littéral `2.1.0` ; `scripts/publish_release.py` ne corrige plus l'artefact generé ni un literal Java inexistant, et regenerer `data.js` apres publication. `scripts/boot_check.py` compare aussi `noticeId` et distingue "serveur local indisponible" d'une divergence.
- Contrat documente dans `mobile/android/architecture/SYNC_CONTRACT.md`. Aucun APK compile/signe, aucun push Git, aucun deploiement Render, aucun `publish_release.py` execute. `deploy_ready` reste intact en mode strictement local.

---

# REGLE 116 — Visuel local, deck epingle et direction Flutter (27 novembre 2026)

- Le deck constructeur `mobile/www/index.html` est desormais place **avant** le catalogue de cartes : il reste epingle (`position: sticky`) pendant le defilement de la selection. Decalage : `128px` sans maintenance, `184px` quand `body.maint-visible` (bandeau + barre superieure), soit aucun chevauchement. Hauteur stabilisee a 240 px en 4 x 2 et 2 x 4.
- Audit visuel local : les sept ecrans (`home`, `analyse`, `decks`, `tournois`, `arenes`, `en ligne`, `a propos`) et `travail.html` presentent 0 erreur console et aucun debordement horizontal ; les libellestronques des icones de strategie sont volontaires (`text-overflow: ellipsis`), pas une regression.
- Automatisation curseur : `pyautogui`, `pynput` et `uiautomation` ne sont pas installes. Le positionnement natif `System.Windows.Forms.Cursor` fonctionne et a ete utilise ; les clics visibles sont effectues via le navigateur integre. Aucun outil externe n'a ete installe.
- Direction native : `mobile/flutter_plan/` contient un plan et des templates `.tmpl` (hors build) pour une application Flutter offline-first connectee au backend Python : Drift/SQLite, `ApiClient`, `SyncWorker`, UI adaptative telephone/tablette, `API_CONTRACT.md`. Flutter/Dart ne sont pas installes : aucun check Dart, aucun projet compile, aucun APK modifie.
- Ce travail reste strictement local : aucun push Git, aucun deploiement Render, aucune publication, aucun changement chez les membres. `deploy_ready` n'est pas resynchronise.


---

# REGLE 117 — Commande de vérification automatique sans balisage Markdown (27 Novembre 2026)

- Le fichier `.opencode/.completion-check-command` (copié de `$Sync\completion-check-command`, le kit OneDrive `opencode-sync`) contenait un bloc Markdown ```` ```bash ```` / ```` ``` ```` autour de `npm run check`. Le plugin completion-check-command l'exécutait littéralement dans PowerShell, ce qui produisait l'erreur `'```bash' n'est pas reconnu en tant que commande interne`.
- Correction apportée **à la source de vérité** (`C:\Users\youssef\OneDrive\opencode-sync\completion-check-command`) puis répercutée dans le projet : le fichier contient uniquement `npm run check` (aucun balisage, aucun BOM). Les deux fichiers ont le même hash SHA-256.
- Aucun autre fichier de configuration ou de commande active ne contient de balisage exécutable ; les occurrences restantes de ```` ```bash ```` sont uniquement dans la documentation Markdown (`DOCUMENTATION_TOTALE.md` et son miroir `deploy_ready`), où elles sont légitimes.
- Vérification après correction : `npm run check` code 0 (génération, build, lint, 63 tests, postcheck → verify → RESULTAT: SAIN). Aucun push Git, aucun déploiement Render, aucun APK compilé/signé, aucune publication.

- Précision importante : le plugin `completion-check-command` lit la commande par défaut **au moment de la création de la session** et la garde en mémoire. La correction du fichier sur disque ne suffisait donc pas pour la session déjà ouverte. La commande a été ré-enregistrée pour cette session via `POST /api/session/{sessionID}/command` avec un bloc `bash` contenant `npm run check` ; le plugin exécute désormais la commande corrigée.

---

## Déploiement complet du 27 novembre 2026 — v2.2.16 / build 101

- Après l'approbation explicite de Youssef, la publication a démarré en v2.2.15/build 100 : decks conformes aux règles du jeu, carte jaune synchronisée, flux local vidé entre deux tâches, confort visuel, APK signé b100.
- La vérification publique a révélé que `/api/live/status` affichait `synced: false` depuis Render parce que l'auto-appel HTTP vers `/api/version` y est bloqué. Correction apportée dans la source de vérité : sur l'hôte public, le manifeste local est utilisé comme référence distante ; test dédié ajouté (`test_live_status_synced_on_public_host`).
- Une seconde publication v2.2.16/build 101 a then été effectuée. Deux commits ont été poussés sur `main` (`4cd332d`, puis `a9c7433`) ; Render a redéployé automatiquement.
- Contrôles publics : `/api/version` = 2.2.16 / build 101, `noticeId` `2026-11-27-v2.2.16-b101`, notes professionnelles de version ; `/api/live/status` = `synced: true` ; `/download/app.apk` identique octet pour octet à l'APK signé `03c285212274b6791a96d2485cd0af7110a79215c79220b0434fad33173a6ade`.
- Sécurité : `.env`, jetons, mots de passe, codes de réinitialisation, téléversements et base de données vivante ont été exclus du miroir `deploy_ready` avant chaque commit. Aucun secret n'a été publié.
- La sauvegarde miroir unique a été rafraîchie après vérification finale.
