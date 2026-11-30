# DOCUMENTATION TOTALE — The Black Beast

Document unique regroupant tous les fichiers Markdown du projet. Chaque section garde le nom du fichier original et son contenu intégral.

> **Version courante : 2.3.1 (build 112).**
> Règle : à chaque modification ou amélioration, incrémenter le numéro de build dans `mobile/www/version.json`, et la version mineure quand la modification est importante. Mettre à jour aussi les autres déclarations de version (backend, application Windows, Android, données mobiles).
> 
> ⚠️ Divergence préalable corrigée : l'état réel du projet (code, version.json, Render, build.gradle) est en 2.1.6/build 84. L'annonce précédente de 2.1.12/build 94 ne correspondait pas à des modifications code effectives — cette divergence a été consignée dans le cahier des charges (CAHIER_DES_CHARGES.md) et corrigée ici pour refléter l'état réel.
> Règle : à chaque modification ou amélioration, incrémenter le numéro de build dans `mobile/www/version.json`, et la version mineure quand la modification est importante. Mettre à jour aussi les autres déclarations de version (backend, application Windows, Android, données mobiles).

## ⚠️ PETITS DÉTAILS À TOUJOURS RESPECTER (mémoire du projet)

1. **Session unique et agents synchronisés pour les deux volets, sans duplication de décision.**
2. **Volet 1 : applications The Golden Clean, Nettoyeur PC Réel, The Golden Clean Android/APK et Clash Royale The Golden Beast.**
3. **Volet 2 : site yousseftuto14.github.io, profil GitHub et Microsoft Edge avec contrôle visuel réel.**
4. **Source de vérité unique partagée entre les deux volets : version, compteur, lien et nom de projet identiques partout.**
5. **Aucun agent ne peut écrire une version, un compteur, un lien ou un nom de projet différent d'une autre source.**
6. **Chaque action Agent 1 est répercutée et vérifiée dans Microsoft Edge par Agent 2, et inversement.**
7. **Exécution exacte des consignes, sans déformation ni interprétation abusive.**
8. **Aucune contestation, aucun évitement et aucun faux prétexte pour ne pas appliquer une règle.**
9. **Vérifier l'état réel des releases, versions, modules et dépôts avant toute affirmation.**
10. **Respecter la chronologie de versions PC 5.4.0 puis 5.5.0 et Android 3.13.0 puis 3.14.0.**
11. **Respecter la version courante de The Golden Beast et ne jamais inventer une version publiée.**
12. **Maintenir le décompte réel de 34 modules et le reporter identiquement sur tous les supports.**
13. **Aligner les 79 commits sur 4 dépôts : github.io 39, the-golden-clean-android 16, YoussefTuto14 14, nettoyeur-pc-reel 10.**
14. **Ne jamais confondre MC5-Trainer avec les quatre dépôts officiels du décompte.**
15. **Aucune improvisation destructive : toute suppression est ciblée, justifiée et vérifiée.**
16. **Travailler par étapes atomiques incrémentales, chacune validée avant la suivante.**
17. **Vérification post-action obligatoire : relire, régénérer, tester, puis constater.**
18. **Aucun faux succès : si une action échoue, le dire explicitement et proposer la suite réelle.**
19. **Traçabilité des décisions, des fichiers modifiés et des contrôles effectués.**
20. **Protéger le travail existant : ne jamais écraser une modification non comprise.**
21. **Corriger immédiatement toute incohérence détectée entre code, docs, site et release.**
22. **Privilégier la stabilité avant l'ajout de nouvelles fonctionnalités.**
23. **Rendre les dépendances explicites et vérifier leur disponibilité avant compilation.**
24. **Gérer explicitement les erreurs : chargement, succès, échec et état vide.**
25. **Favoriser la réversibilité par petites étapes et sauvegardes vérifiables.**
26. **Réutiliser le code existant au lieu de dupliquer des composants ou des règles.**
27. **Adopter un nommage explicite et cohérent pour fichiers, variables, routes et identifiants.**
28. **Écrire des commentaires utiles qui expliquent le pourquoi, jamais du bruit.**
29. **Supprimer le code mort, les doublons inutiles et les anciennes règles conflictuelles.**
30. **Maintenir une identité visuelle et textuelle cohérente sur site, application et profil.**
31. **Lire les lignes exactes avant toute modification et ne jamais deviner le contexte.**
32. **Reproduire l'indentation existante dans les fichiers sources.**
33. **Relire le fichier après chaque édition pour confirmer le résultat.**
34. **Garantir l'équilibre des balises HTML, Pug et XML.**
35. **Respecter strictement la syntaxe JavaScript, TypeScript, CSS, Dart, Python, C# et Shell.**
36. **Échapper correctement les caractères spéciaux dans les chaînes et expressions régulières.**
37. **Écrire les fichiers en UTF-8 sans BOM.**
38. **Maintenir des fins de ligne cohérentes dans tout le projet.**
39. **Exécuter immédiatement le générateur du site après modification d'un générateur.**
40. **Inspecter visuellement et structurellement les fichiers générés.**
41. **Lancer flutter analyze ou l'équivalent avant toute publication Flutter.**
42. **Vérifier la compilation réelle avant de déclarer un build réussi.**
43. **Ne jamais référencer un symbole, une route ou un fichier inexistant.**
44. **Interdire les identifiants HTML dupliqués et les blocs dupliqués.**
45. **Corriger de façon ciblée : ne pas remplacer globalement à l'aveugle.**
46. **Vérifier les liens, chemins et ancres après modification.**
47. **Valider la conformité JSON, YAML et fichiers de configuration.**
48. **Utiliser des expressions régulières délimitées et testées sur un extrait.**
49. **Ne jamais appliquer un remplacement global sans contrôle ciblé.**
50. **Contrôler l'orthographe, la casse et la cohérence des libellés.**
51. **Éviter les caractères invisibles et les espaces parasites.**
52. **Interdire les imports circulaires et les dépendances implicites.**
53. **Expliciter les états asynchrones : chargement, succès, erreur, vide.**
54. **Ne pas laisser de constantes magiques non expliquées.**
55. **Empêcher toute régression silencieuse : comparer avant et après.**
56. **Maintenir la cohérence des types de données entre sources et consommateurs.**
57. **Protéger les accès contre null et undefined.**
58. **Écrire des scripts de build idempotents, lisibles et sûrs.**
59. **Vérifier les journaux de build et de test après chaque exécution.**
60. **Garder les sources et les artefacts synchronisés en permanence.**
61. **Découper le travail en étapes propres, chacune validée séparément.**
62. **Valider chaque étape avant de passer à la suivante.**
63. **Contrôler rigoureusement les métadonnées de release : tag, notes, assets, digest.**
64. **Ne laisser aucune erreur de syntaxe non corrigée dans le code livré.**
65. **Ne pas déclarer une correction tant que la relecture n'est pas faite.**
66. **Vérifier les fichiers de données sources avant de régénérer.**
67. **Contrôler que le script de génération existe et est documenté.**
68. **Ne jamais modifier un artefact généré à la main.**
69. **Conserver une séparation claire entre source de vérité et sortie dérivée.**
70. **Vérifier la syntaxe de chaque fichier modifié avant validation finale.**
71. **Ne jamais créer de fonction factice ni de résultat simulé.**
72. **Ne jamais inventer de gain de RAM ou d'espace disque.**
73. **Rester honnête sur les limites d'Android sans root.**
74. **Toujours exiger la confirmation système pour installer un APK.**
75. **Vérifier le SHA-256 avant de proposer ou d'installer une mise à jour.**
76. **Rejeter tout fichier corrompu ou dont l'empreinte ne correspond pas.**
77. **Définir le périmètre exact avant toute suppression de fichiers.**
78. **Ne jamais précocher une option destructive.**
79. **Respecter strictement les listes blanches de fichiers et de chemins.**
80. **Protéger les chemins critiques du système et de l'utilisateur.**
81. **Traiter les données localement par défaut, sans envoi caché.**
82. **Interdire toute télémétrie non consentie.**
83. **Horodater les journaux et les rendre accessibles à l'utilisateur.**
84. **Séparer scan, aperçu et suppression en trois phases distinctes.**
85. **Demander une double confirmation pour toute action destructive.**
86. **Afficher des tailles réelles, jamais des estimations trompeuses.**
87. **Gérer avec élégance les erreurs de permission et le scoped storage.**
88. **Vérifier la sûreté des chemins sur PC avant suppression.**
89. **Télécharger dans un emplacement temporaire dédié puis vérifier l'intégrité.**
90. **Nettoyer les fichiers temporaires de mise à jour obsolètes.**
91. **Déclarer honnêtement l'état réel des assets de release.**
92. **Ne jamais afficher un bouton de téléchargement direct qui pointe vers une release sans asset.**
93. **Utiliser les URLs exactes de dépôt, release et téléchargement.**
94. **Prévoir timeout, reprise et erreur réseau explicites.**
95. **Ne jamais installer un binaire non vérifié.**
96. **Appliquer le principe du moindre privilège.**
97. **Expliquer clairement chaque permission demandée.**
98. **Traiter les gros volumes de façon asynchrone sans geler l'interface.**
99. **Permettre l'annulation propre des analyses longues.**
100. **Rendre fidèlement le rapport après nettoyage ou analyse.**
101. **Ne jamais promettre de miracle ni de résultat non mesuré.**
102. **Garder cohérence entre état interne et état affiché.**
103. **Vérifier la sûreté des liens symboliques avant action.**
104. **Empêcher la suppression massive accidentelle.**
105. **Formater les tailles de façon lisible et exacte.**
106. **Afficher des horodatages précis et compréhensibles.**
107. **Isoler les erreurs par module pour éviter la panne globale.**
108. **Respecter la version sémantique et synchroniser version interne et affichée.**
109. **Vérifier les sommes de contrôle avant publication.**
110. **Afficher des messages d'erreur clairs et actionnables.**
111. **Respecter le choix explicite de l'utilisateur.**
112. **Ne jamais modifier silencieusement un paramètre.**
113. **Conserver la traçabilité des actions pour audit.**
114. **Surveiller la stabilité mémoire lors des analyses longues.**
115. **Gérer les fichiers verrouillés sans crash.**
116. **Définir des catégories d'analyse lisibles.**
117. **Éviter les faux positifs dangereux.**
118. **Gérer les chemins vides ou invalides avec un message clair.**
119. **Maintenir la cohérence des compteurs affichés.**
120. **Ne jamais stocker de secret dans le code ou les fichiers générés.**
121. **Vérifier les ressources graphiques et leur rendu réel.**
122. **Garantir un rechargement et une réouverture prévisibles.**
123. **Garder la mémoire des règles actives à chaque étape.**
124. **Protéger les fichiers de configuration et ne jamais exposer de secret.**
125. **Valider permissions et limites avant toute opération sensible.**
126. **Afficher des icônes explicites et cohérentes.**
127. **Ajouter des infobulles utiles sur les actions importantes.**
128. **Utiliser des libellés sémantiques et compréhensibles.**
129. **Réserver le rouge aux alertes réelles et aux actions destructives.**
130. **Garantir des cibles tactiles d'au moins 48x48dp sur Android.**
131. **Espacer les actions destructives des actions ordinaires.**
132. **Respecter le geste de retour Android et le bouton précédent web.**
133. **Supporter entièrement le clavier et la navigation séquentielle.**
134. **Rendre le focus visible en permanence.**
135. **Utiliser des retours haptiques mesurés et non excessifs.**
136. **Garantir un contraste suffisant pour tous les textes.**
137. **Maintenir des thèmes clair et sombre cohérents.**
138. **Concevoir une mise en page responsive sans débordement.**
139. **Établir une hiérarchie visuelle claire et sobre.**
140. **Utiliser des libellés courts et non ambigus.**
141. **Fournir un feedback visuel immédiat après chaque action.**
142. **Empêcher les doubles clics et les actions simultanées.**
143. **Concevoir des modales claires avec des actions distinctes.**
144. **Permettre la fermeture par Échap et par clic extérieur.**
145. **Aligner régulièrement les éléments et les icônes.**
146. **Éviter les textes tronqués et illisibles.**
147. **Prévoir des états vides informatifs.**
148. **Rendre le chargement non bloquant.**
149. **Uniformiser la taille et le style des icônes.**
150. **Rendre les filtres et thèmes accessibles.**
151. **Respecter un ordre de tabulation logique.**
152. **Permettre Échap pour annuler et Entrée/Espace pour valider.**
153. **Interdire tout piège clavier dans une modale.**
154. **Garder une taille de police lisible sur mobile.**
155. **Soigner l'interlignage pour la lisibilité.**
156. **Différencier liens, boutons, badges et textes.**
157. **Harmoniser les badges de version et de statut.**
158. **Assurer une navigation fluide sans saut visuel.**
159. **Éviter tout défilement horizontal.**
160. **Respecter les zones de sécurité Android et les encoches.**
161. **Utiliser des animations sobres et utiles.**
162. **Respecter prefers-reduced-motion.**
163. **Clarifier les actions irréversibles avant validation.**
164. **Utiliser des couleurs de statut cohérentes.**
165. **Rendre les listes et tableaux accessibles.**
166. **Associer un libellé à chaque champ de saisie.**
167. **Empêcher tout chevauchement de texte.**
168. **Activer le lazy-loading sans décalage de mise en page.**
169. **Indiquer clairement les liens externes.**
170. **Harmoniser en-têtes et pieds de page.**
171. **Formater lisiblement le code et les messages de commit.**
172. **Proposer une navigation rapide accessible.**
173. **Harmoniser l'esthétique globale du site et des applications.**
174. **Vérifier visuellement chaque modification d'interface.**
175. **Supprimer les composants orphelins ou cassés.**
176. **Afficher clairement empreintes et permissions.**
177. **Guider les flux en étapes courtes et compréhensibles.**
178. **Valider en continu l'ergonomie et l'accessibilité.**
179. **Vérifier l'accessibilité et la lisibilité mobile après chaque changement visuel.**
180. **Éviter les doublons d'indicateurs d'état dans l'interface.**
181. **Appliquer systématiquement le contrôle Microsoft Edge lors d'une mise à jour d'application.**
182. **Auditer les releases réelles avant d'écrire une version sur le site.**
183. **Vérifier les assets réels avant d'afficher un lien de téléchargement.**
184. **Aligner les versions partout, y compris Golden Beast 2.2.24.**
185. **Supprimer les versions obsolètes des pages et catalogues.**
186. **Purger les mentions obsolètes de Nettoyeur PC Réel quand Golden Clean est actif.**
187. **Maintenir le décompte réel de 34 modules.**
188. **Vérifier les liens de dépôt, release et téléchargement.**
189. **Ouvrir github.io et le profil GitHub dans Edge pour un contrôle réel.**
190. **Effectuer un contrôle Edge intermédiaire et un contrôle final.**
191. **Vérifier le rendu après chaque modification visible.**
192. **Pour les modales GitHub non automatisables, utiliser une vérification fiable ou demander un clic précis.**
193. **Utiliser des contrôles HTTP et raw quand l'interface ne suffit pas.**
194. **Garder cohérence entre profil GitHub et site.**
195. **Mettre à jour les notes de release en même temps que le code.**
196. **Tester en Edge les thèmes clair et sombre.**
197. **Tester en Edge les filtres, le widget commits et le lazy-loading.**
198. **Tester en Edge la Roadmap et la carte Golden Beast.**
199. **Garantir qu'aucun bouton de téléchargement ne soit cassé.**
200. **Inspecter plusieurs sections du site dans Edge, pas seulement la page d'accueil.**
201. **Corriger immédiatement tout écart détecté dans Edge.**
202. **Déclarer explicitement ce qui a été vérifié dans Edge.**
203. **Déclarer explicitement les clics manuels restant nécessaires.**
204. **Ne jamais affirmer un état en ligne non vérifié.**
205. **Maintenir des pages en 200 OK.**
206. **Boucler Agent 1, Agent 2 et Edge avant clôture.**
207. **Reporter fidèlement les limites rencontrées sur GitHub.**
208. **Ne pas inventer de validation visuelle non effectuée.**
209. **Garder le site et le profil synchronisés après chaque push.**
210. **Conserver une trace des contrôles Edge dans le rapport final.**
211. **Épurer la structure du profil GitHub et du site.**
212. **Structurer le README de profil avec À propos, projets et liens clairs.**
213. **Refondre la page À propos et l'accueil pour plus de clarté.**
214. **Organiser les fichiers du dépôt par catégories lisibles.**
215. **Supprimer les fichiers superflus après audit précis.**
216. **Mettre en avant quatre projets clés et seulement ceux-là.**
217. **Épingler The Golden Clean, Nettoyeur PC Réel, yousseftuto14.github.io et The Golden Beast.**
218. **Vérifier les épingles sur le profil GitHub et sur l'accueil du site.**
219. **Réaliser cinq améliorations GitHub : README, métadonnées, épingles, release tracking, nettoyage.**
220. **Réaliser cinq améliorations site : thèmes, filtres, widget commits, lazy-loading, Roadmap et version.**
221. **Présenter les fonctionnalités réelles sans exagération.**
222. **Garantir des liens accessibles et descriptifs.**
223. **Uniformiser les badges et les statuts.**
224. **Vérifier routes et ancres pour éviter les 404.**
225. **Surveiller la performance après chaque ajout.**
226. **Générer le site de façon reproductible et propre.**
227. **Vérifier le site après chaque push.**
228. **Rapporter clairement les limites techniques rencontrées.**
229. **Produire un rapport final structuré : audit, refonte, contrôle Edge, actions manuelles, prochaine étape.**
230. **Maintenir la coordination continue entre les deux agents.**
231. **Respecter les versions cibles définies par l'utilisateur.**
232. **Ne jamais oublier une consigne précédente tant qu'elle n'est pas honorée.**
233. **Garder une exactitude factuelle permanente.**
234. **Privilégier la clarté dans toutes les réponses.**
235. **Privilégier la propreté du code et des fichiers.**
236. **Ne jamais précipiter une livraison non vérifiée.**
237. **Répondre directement sans détour inutile.**
238. **Maintenir un niveau de qualité soutenu sur toutes les étapes.**
239. **Appliquer l'intégralité des règles 1 à 255 sans exception.**
240. **Ne pas remplacer une règle par une approximation.**
241. **Conserver l'historique append-only des mémos et décisions.**
242. **Ne jamais réécrire l'historique pour masquer une erreur.**
243. **Documenter les corrections dans les notes de suivi.**
244. **Maintenir le fichier de suivi agent à jour.**
245. **Garder le flux direct actif dès la seconde zéro.**
246. **Ne jamais geler l'interface pendant une analyse.**
247. **Ne jamais fermer un panneau avant validation ou annulation explicite.**
248. **Zéro décalage d'interface pendant les mises à jour.**
249. **Accessibilité et performance sont obligatoires, pas optionnelles.**
250. **Toute règle non comprise doit être signalée avant action.**
251. **Règle 251 : contrôle visuel et fonctionnel réel dans Microsoft Edge après chaque action Agent 1 ou Agent 2.**
252. **Règle 252 : épingler et mettre en avant les quatre projets clés sur le profil GitHub et l'accueil du site.**
253. **Règle 253 : refondre README de profil, À propos, accueil et organisation des fichiers.**
254. **Règle 254 : clôturer chaque cycle par un rapport structuré avec une seule prochaine étape.**
255. **Règle 255 : respecter intégralement et simultanément les règles 1 à 255, sans oubli ni contradiction.**
256. **Exécution séquentielle maîtrisée par lots, protection des modules validés et verrouillage local strict** : exécuter toutes les demandes par lots séquentiels, sans sauter ni casser une fonctionnalité déjà validée ; ne jamais déplacer, renommer ou corrompre un module déjà structuré et vérifié (corriger uniquement un défaut réel). Maintenir le flux direct actif dès la seconde 0 avec barre de pourcentage fluide, sans gel ni défilement horizontal, et garantir l'ouverture et la fermeture propres de chaque modale, tiroir, panneau et vue. Garder tout travail 100 % local, sans git push, déploiement Render ni publication externe avant validation explicite de Youssef ; terminer par un seul backup miroi robocopy ... /MIR vers C:\Users\youssef\Desktop\The Black Beast - SAUVEGARDE après réussite des contrôles locaux.

257. **Synchronisation obligatoire profil GitHub et site a chaque mise a jour (v2.3.1)** : a chaque mise a jour d'application, l'agent doit mettre a jour simultanement le profil GitHub (README) ET le site yousseftuto14.github.io, verifier le rendu reel dans Microsoft Edge, et consigner la synchronisation dans DOCUMENTATION_SUIVI_AGENT.md, MEMOIRE_CONVERSATIONS.md et data/agent_suivi.json sans reecrire l'historique append-only. Cette regle est permanente.

258. **Regle capitale 258 - suggestions reellement cochables** : en fin de tache, toute liste de suggestions professionnelles doit etre presentee via un formulaire interactif a selection multiple (cases reellement cochables, outil `question` avec `multiple: true`), jamais sous forme de cases Markdown `[ ]` non cliquables. L'utilisateur coche lui-meme ; aucune suggestion n'est imposee ni pre-cochee par l'agent. Les suggestions retenues sont appliquees puis consignees en append-only dans les six documents de suivi et les deux `data/agent_suivi.json`.

259. **Regle capitale 259 - protocole Option A sous perimeter strict** : suite au choix de Youssef, lancer l'Option A (modernisation Flutter/Dart, mises a jour APK a deux choix comme Golden Clean, eradication totale de Render, site GitHub complet, nettoyage des sources) en respectant un perimeter exclusif limite aux 8 fichiers de pilotage et de suivi de The Golden Beast, sans toucher aux autres projets, ni git push, ni deploiement Render, ni publication externe avant validation explicite. Executer par 13 lots disjoints sequentiels en priorite locale ; conserver les mentions Render historiques comme inactives sans effacer l'historique append-only ; cibler Flutter/Dart ; harmoniser la mise a jour a deux choix ; garder `the-golden-beast-site-v2` comme depot canonique ; presenter toute suggestion via formulaire interactif a selection multiple (regle 258) ; terminer par un seul backup miroi robocopy ... /MIR apres reussite des controles locaux. Version 2.3.7/build 118, travail local en cours, aucun deploiement effectue.

260. **Regle capitale 260 - phase 2 Option A : architecture connectee, maintenance proprietaire et reintegration V2** : suite a la consigne du 2026-11-30 (@2115@) et au choix utilisateur @2118@, The Golden Beast adopte une architecture connectee de type Clash Royale dont la maintenance reste sous controle exclusif du proprietaire Youssef. Reintegrer integralement le contenu V2 deja valide dans l'application Flutter/Dart comme source de verite unique, harmoniser logos et graphisme sur l'APK, le site dedie et le profil GitHub, separer strictement les canaux developpeur et membre, generaliser la mise a jour APK a deux choix (comparaison avant telechargement, taille et SHA-256, libelles honnetes), maintenir zero Render et 100 % GitHub (Releases et Pages), executer en 13 lots disjoints par sous-agents, rester local-first sans git push ni publication avant validation explicite, presenter toute suggestion via formulaire interactif a selection multiple (regle 258), et terminer par un seul backup miroi robocopy ... /MIR apres reussite des controles locaux. Version 2.3.8/build 119, travail local en cours, aucun deploiement effectue.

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
`C:\Users\youssef\Desktop\dossier complet github\02_THE_GOLDEN_BEAST\source`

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

1. Sur ton Bureau, ouvre `C:\Users\youssef\Desktop\dossier complet github\02_THE_GOLDEN_BEAST\source`.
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
- Le projet de travail reste **toujours** `C:\Users\youssef\Desktop\dossier complet github\02_THE_GOLDEN_BEAST\source`, sur le même Bureau et le même ordinateur.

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
`C:\Users\youssef\Desktop\dossier complet github\02_THE_GOLDEN_BEAST\source` :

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

## 29 novembre 2026 - Centralisation du dossier unique et suggestions retenues

Nouvelle organisation : tout le travail passe par `C:\Users\youssef\Desktop\dossier complet github`.
Cinq blocs restructurÃ©s : `00_PILOTAGE` (sources de verite), `01_THE_GOLDEN_CLEAN`
(v5.9.0 PC / 3.18.0+23 Android), `02_THE_GOLDEN_BEAST/source` (2.3.1/b112),
`03_SITE_GITHUB` (ex-GITHUB CONFIG), `OUTILS/flutter_sdk` ; elements obsolescent
isoles dans `_ARCHIVE` (snapshot 2.2.24/b109, Capacitor v1.0, brouillon 166 Mo).
Aucune suppression effectuee. Chemins absolus propages dans 34 fichiers textes.
PAT GitHub retire du remote de `deploy_ready` (rotation a faire cote GitHub).
`npm run generate` puis `npm run check` : code de sortie 0, 71 pytest, regles 257 uniques.
Suggestions professionnelles retenues (selection multiple, 8/8) : securite PAT/secrets,
organisation GitHub, SEO du site, accessibilite, performance/artefacts, coherence
identitaire, amelioration native, analyse reguliere. Details dans `SUGGESTIONS_PROFESSIONNELLES.md`.
Prochaine etape : validation de la liste de purge des artefacts regenerables.
## CORRECTIF 29 novembre 2026 - suppression totale de Render

Les URLs `the-black-beast.onrender.com` mentionnees ci-dessus sont historiques et
ne doivent plus etre utilisees. The Golden Beast 2.3.2 (build 113) est une
application native autonome : l'interface est embarquee dans l'APK, la mise a
jour est verifiee sur les GitHub Releases avec verification SHA-256, et le
site de reference est https://yousseftuto14.github.io/the-golden-beast.html .
Aucun serveur externe n'est requis au demarrage ni pour les mises a jour.
## 29 novembre 2026 - The Golden Beast 2.3.2/b113 : APK natif, SHA-256, fin de Render

Diagnostic : maintenance.json a true, Render en HTTP 503, release v2.3.1-b112 sans asset APK (repli 404).
Corrections : maintenance false, Render supprime totalement (code, pages, docs, boot_check local),
fetchVersionManifest exige un asset .apk, downloadUpdate/installUpdate verifient taille et SHA-256.
Version 2.3.2 / build 113, tag v2.3.2-b113, APK 38 791 760 octets, SHA-256
54639369b3846c06f2e6f04eb3ca83c8688f8c6e4ae741e994ae48bf9cbfa328, signe avec blackbeast-release.jks.
Build Gradle 8.9 / JDK 17 / SDK 35 reussi en 27s. npm run generate OK, npm run check code 0
(71 pytest, 54 fichiers lint, 257 regles, RESULTAT: SAIN). Commit local deploy_ready f54f5ba, sans push.
Site : VERSIONS_CENTRALES.json est la source unique lue par build-site-v2.mjs et build-readme.mjs ;
pages -v2, README profil, beast-readme.md et pages v1 corrigees, apercu verifie.
Publication GitHub Releases et pages site pretes : en attente du jeton GitHub (jamais stocke) ou d'une
session Edge authentifiee port 9223. Les versions v2.2.22-b107 et v2.2.23-b108 sont conservees.
Suggestions professionnelles 8/8 reconduites et detaillees dans SUGGESTIONS_PROFESSIONNELLES.md.
## 29 novembre 2026 - Publication reelle The Golden Beast 2.3.2-b113 et site synchronise

Release GitHub v2.3.2-b113 publiee via session Edge authentifiee (CDP 9223) : asset
TheGoldenBeast-v2.3.2-b113.apk, 38 791 760 octets, sha256 54639369b3846c06f2e6f04eb3ca83c8688f8c6e4ae741e994ae48bf9cbfa328
(verifie par API GitHub : digest distant identique). Versions b107 et b108 conservees.
README du depot the-black-beast cree ; README du profil YoussefTuto14 et 11 pages de
yousseftuto14.github.io commitees depuis VERSIONS_CENTRALES.json (pages invariantes verifiees SAME).
Rendu live verifie : 5.9.0 / 3.18.0 / 2.3.2-b113, lien APK direct, pas de Render ni de maintenance.
Audit Lighthouse sur la page d accueil : accessibilite 1, bonnes pratiques 1, SEO 1, aucun echec.
Purge journalisee effectuee : 5 061 fichiers, 1 549 483 624 octets, JOURNAL_PURGE.csv.
Signature GPG non publiee : aucune cle privee fournie (pas de .asc invente). Rotation du PAT a faire par Youssef.
## 29 novembre 2026 - Mise a jour directe dans la section A propos (The Golden Beast 2.3.3-b114)

Demande : le bouton Verifier les mises a jour doit comparer en temps reel la version installee
(fournie par AndroidBridge) a la derniere release GitHub, afficher clairement "A jour" ou
"Nouvelle version disponible", et proposer en bas de section deux options distinctes :
Option 1 installation en direct avec progression 0-100 % puis installation native avec gestion
des sources inconnues ; Option 2 telechargement sur GitHub.

Cause de la redirection vers le site : startNativeUpdate() avait un repli systematique
openExternalUrl(githubReleasesUrl()) sur TOUS les chemins d'erreur (fetch, asset absent,
downloadStatus -1, timeout, installUpdate). checkVersion() ecrasait en plus state.config.version
avec la version distante, ce qui rendait les libelles "a jour / nouvelle version" faux.
La permission ACTION_MANAGE_UNKNOWN_APP_SOURCES n'etait pas demandee cote Java.

Corrections : state.installedVersion/installedBuild separes de la version distante,
fetchVersionManifest() renvoie tag/releaseUrl, checkVersion() compare a la version installee,
refreshAboutUpdateStatus() affiche le statut et montre le bloc de deux options,
startDirectUpdate() ne redirige plus jamais vers le site sur erreur, getConfig() renvoie build,
ensureUnknownSources() + canRequestPackageInstalls() dans MainActivity.java, verification
taille + SHA-256 conservee. Version 2.3.3 / build 114 partout.

APK signe : TheGoldenBeast-v2.3.3-b114.apk, 38 793 030 octets, sha256
123fc9cc8c72a06d876cc8285e36a139c0147feaf7fe13b44dd0f8594ec050f0. Release v2.3.3-b114
publiee via Edge CDP 9223 avec asset verifie (digest distant conforme) ; b107, b108 et b113
conserves. 15+1 fichiers sources pousses via cdp6.mjs replacefile2 (version.json, index.html,
app.css, app.js, data.js, MainActivity.java, build.gradle, README.md du depot...), verification
distale : version.json 2.3.3/114, maintenanceMessage vide, aucun onrender.com.
README du profil YoussefTuto14 et pages github.io synchronises depuis VERSIONS_CENTRALES.json
(21 pages comparees au distant, 11 deja identiques). npm run generate OK puis npm run check
code 0 : 71 pytest, lint 54 fichiers, 257 regles MD, RESULTAT SAIN.
Signature GPG toujours en attente d'une cle privee ; rotation du PAT a faire par Youssef.
## 29 novembre 2026 - Suggestions professionnelles retenues (mise a jour directe A propos)

SÃ©lection multiple de Youssef apres la livraison de The Golden Beast 2.3.3-b114 :
- [x] Test Android rÃ©el (Ã  faire par Youssef : installer l'APK v2.3.3-b114, vÃ©rifier l'absence de bandeau de maintenance, tester les deux options de mise Ã  jour depuis Ã€ propos).
- [x] Signature GPG de l'APK Beast (en attente d'une clÃ© privÃ©e fournie par Youssef ; aucune signature inventÃ©e).
- [x] ContrÃ´le rÃ©gulier automatique (dÃ©jÃ  actif : automation every 7 jours, npm run check, prochaine exÃ©cution 06/12/2026).
- [x] Audit SEO/accessibilitÃ© (dÃ©jÃ  terminÃ© : Lighthouse site live accessibilitÃ© 1 / bonnes pratiques 1 / SEO 1, aucun Ã©chec).
- [ ] Rotation du PAT (non retenue dans cette sÃ©lection ; Ã  faire par Youssef sur GitHub si souhaitÃ©).

Ces Ã©tats sont consignÃ©s sans rÃ©Ã©criture de l'historique (append-only).

## 29 novembre 2026 - Deploiement complet The Golden Beast 2.3.4-b115 (option 2 via github.io)

Demande de Youssef : deploiement immediate, deux choix clairs pour la mise a jour depuis le telephone, chaine fiable apres chaque deploiement.

- Version 2.3.4 / build 115, tag v2.3.4-b115. APK local signe : TheGoldenBeast-v2.3.4-b115.apk, 38 793 161 octets, sha256 6ac06fe9581020b67edc008435ab921d078ef4041e5d9ef391116d2c1885eeae.
- Option 1 Installation en direct : telechargement APK dans l'application avec progression 0-100 %, verification taille + SHA-256 native, permission sources inconnues demandee puis installUpdate(). Aucun repli automatique vers le site sur erreur.
- Option 2 Via mon site github.io : siteDownloadsUrl() ouvre https://yousseftuto14.github.io/golden-beast-downloads.html ; cette page contient le lien APK direct et le lien GitHub.
- checkVersion() compare la version installee (natif) a la derniere release GitHub : affiche "A jour" ou "Nouvelle version disponible : vX-bN".
- Release GitHub v2.3.4-b115 publiee avec asset APK (digest distant conforme). Les versions b107, b108 et b114 restent conservees.
- Source GitHub poussee et verifiee identique au local ; site github.io publie (9 pages modifiees) et verifie identique au local ; README du profil et README du depot Beast a jour.
- npm run generate puis npm run check : code 0 (71 pytest, lint 54 fichiers, 257 regles MD, RESULTAT SAIN).
- verifier-chaine.ps1 : VERIFIER_CHAINE_OK (controles distants en WARN uniquement a cause du quota de l'API GitHub publique, deja verifies separement).
- Consignation append-only. Aucune suppression de fichiers.

## 29 novembre 2026 - Derniere partie : onglets uniques, suggestions et chaine fiable

Demande de Youssef : un seul onglet de navigateur par defaut, suggestions avec cases a cocher [ ], application de la derniere liste de suggestions et arret ensuite.

- Un seul onglet Edge/CDP utilise pour les operations GitHub : cdp6.mjs navigue dans l'onglet existant (replacefile2/createfile2). Un second onglet n'est ouvert que si une verification doit rester visible pendant une edition, avec explication prealable.
- Test automatique anti-regression ajoute dans tests/test_online.py : test_native_direct_update_never_falls_back_to_site verifie qu'aucun repli site n'existe dans startDirectUpdate() cote natif, que les quatre boutons GitHub passent par siteDownloadsUrl() et que les permissions sources inconnues sont demandees cote Java.
- Controle hebdomadaire etendu : controle_hebdo.ps1 enchaine npm run check, verifier-chaine.ps1, les pages live github.io (downloads, cv, the-golden-beast), la page release live et un HEAD sur l'asset APK. Rapport append-only dans RAPPORT_CONTROLE_HEBDO.md. Nouvelle automation active aut_2280584e0001DesD8RaeAu80Gs, every 7 days, prochaine execution 06/12/2026.
- Guide de publication CDP cree : 00_PILOTAGE/GUIDE_PUBLICATION_CDP.md (onglet unique, manifeste, build, site, release asset, push source et pages, verifications, depannage).
- Verification finale des 3 applications consignee dans 00_PILOTAGE/VERIFICATION_FINALE_3_APPS.md : Beast 2.3.4/b115, Golden Clean Android 3.18.0, Nettoyeur PC 5.9.0, sources distales conformes et aucune dependance serveur.
- Controle reel : CONTROLE_HEBDO_OK, verifier-chaine OK, 72 pytest, npm run check code 0.

Cette section est ajoutee sans reecriture de l'historique (append-only).

## 29 novembre 2026 - Correction pont natif et deploiement 2.3.5-b116

Demande de Youssef : erreur "Value undefined of type java.lang.String cannot be converted to JSONObject" lors de l'installation directe, decalage de version affichee (v2.3.3 en haut, 2.3.4 a l'accueil), et chaine de mise a jour fiable pour les membres.

Cause identifiee : native() dans mobile/www/js/app.js passait des objets JavaScript a AndroidBridge.call(String, String). Le WebView les convertissait en "undefined" ; new JSONObject("undefined") cote MainActivity.java levait une exception, renvoyait {"error": ...} et startDirectUpdate() abandonnait. Le badge haut affichait la version native installee tandis que l'accueil affichait la release distante ; checkVersion() passait "changed" au lieu de "newer" a showUpdateNotice(), d'ou le message incoherent "aucune mise a jour possible".

Corrections appliquees :
- native() serialise systematiquement le payload avec JSON.stringify ; MainActivity.java rejette defensivement null, vide, "undefined" et "[object Object]".
- renderInstalledVersion() unique : version installee (natif) et derniere release (GitHub) sont distinctes et affichees ensemble ; repli manifeste via raw.githubusercontent.com si l'API GitHub renvoie 403.
- Option 1 : installation directe dans l'application avec progression 0-100 % et verification taille + SHA-256 ; option 2 : passage par yousseftuto14.github.io puis GitHub, sans repli site sur les chemins d'erreur de l'option 1.
- Version 2.3.5 / build 116 centralisee dans VERSIONS_CENTRALES.json, version.json, app.js, data.js, build.gradle et notice_id.json.
- APK signe : TheGoldenBeast-v2.3.5-b116.apk, 38 793 792 octets, SHA-256 e2e9003d03211274cf979b939e87a8d52a3ad547def5cdced806f705f3c505fa.
- Release GitHub v2.3.5-b116 publiee avec asset verifie ; b107, b108, b114 et b115 conserves.
- Site github.io : pages guide-publication.html (guide + checklist avant publication) et rapport-deploiement.html (rapport dans "A propos") generees et liees ; controle automatique passe de hebdomadaire a quotidien (aut_2281387c00011kwfTrOpG5ajzE).
- npm run generate puis npm run check : code 0 (72 pytest, RESULTAT SAIN).

En attente externe : rotation du PAT par Youssef, fourniture d'une cle privee GPG pour le .asc (aucune signature inventee), test Android reel par Youssef. Aucun PAT affiche ni stocke. Historique append-only respecte.

## 29 novembre 2026 - Audit global et deploiement 2.3.6-b117

Demande de Youssef : analyse complete et approfondie du site, du profil GitHub, de The Golden Beast et des autres applications, puis application des suggestions validees, sans modification avant validation.

Constat principal : ReferenceError dans mobile/www/js/app.js (esc(installed) sans variable declaree) avalee par checkVersion(), ce qui empechait refreshAboutUpdateStatus() et le bouton "Verifier les mises a jour". L'application live github.io/beast/ etait encore en 2.3.1/b112 avec message de maintenance. Le flux RSS etait en 5.9.0/3.14.0, le changelog et les telechargements omtaient b113/b114/b115, la description du depot changelog annoncait encore 2.2.23, le topic flask etait present sur the-black-beast et le depot The-Golden-Beast-API etait vide.

Corrections appliquees :
- app.js corrige : esc(state.installedVersion || state.config.version || '') ; state 2.3.6/117 ; aucun repli site sur l'option 1.
- Versions centralisees dans VERSIONS_CENTRALES.json avec historique_installables [b116,b115,b114,b113,b108,b107] et versions_sans_apk.
- APK signe : TheGoldenBeast-v2.3.6-b117.apk, 38 793 924 octets, SHA-256 f797d8ca1e2583b5bc86d53a9cf45e06fe21f4672c29dc6329be818055d56f08.
- Release GitHub v2.3.6-b117 publiee avec asset verifie (digest conforme), b107/b108/b113/b114/b115/b116 conserves.
- Site github.io : feed.xml, sitemap.xml, changelog.html, golden-beast-downloads.html, the-golden-beast.html, cv.html, roadmap.html, guides.html, comparateur.html, guide-statut.html, README profil, guide-publication.html et rapport-deploiement.html synchronises ; github.io/beast/index.html remplace par une redirection et beast/version.json mis a 2.3.6/b117 sans maintenance.
- Pages v1 locales archivees dans 00_PILOTAGE/_ARCHIVE_V1/ et remplacees par des stubs non publicables.
- Depots GitHub : description du depot changelog mise a jour, topic flask retire de the-black-beast, README du depot historique The-Golden-Beast-API ajoute et description corrigee.
- npm run generate puis npm run check : code 0 (72 pytest, RESULTAT SAIN). verifier-chaine.ps1 : VERIFIER_CHAINE_OK.

En attente externe : rotation du PAT par Youssef, fourniture d'une cle privee GPG pour le .asc (aucune signature inventee), test Android reel par Youssef. Aucun PAT affiche ni stocke. Historique append-only respecte.


## REGLE 258 ET CHOIX UTILISATEUR — 2026-11-29

- Regle capitale 258 ajoutee : les suggestions professionnelles en fin de tache doivent etre presentees via un formulaire interactif reellement cochable (`question`, `multiple: true`), jamais avec des cases Markdown `[ ]` non cliquables. L'utilisateur coche lui-meme ; aucune suggestion n'est imposee ni pre-cochee. Les choix retenus sont consignes en append-only dans les 6 documents de suivi et les 2 `data/agent_suivi.json`.
- Choix retenus par Youssef le 2026-11-29 : Surveiller github.io/beast/ ; Cle privee GPG ; Rotation du PAT ; Patch GPG/rotation non prioritaires ; Test Android reel b117.
- Surveillance appliquee : `00_PILOTAGE/outils/controle_hebdo.ps1` verifie desormais `beast/version.json` (version, build, maintenance false, SHA-256) et `beast/index.html` (redirection vers golden-beast-downloads.html et identite The Golden Beast). L'automation quotidienne deja active (`aut_2281387c00011kwfTrOpG5ajzE`) utilise ce script : aucune recreation necessaire.
- Cle GPG et rotation du PAT : actions externes a Youssef, enregistrees comme non prioritaires ; aucun jeton ni cle n'est affiche, stocke ou invente par l'agent.
- Test Android reel b117 : a effectuer par Youssef sur le telephone.
- Site : regle 258 ajoutee au guide de publication et au README de profil (`build-site-v2.mjs`, `build-readme.mjs`); pages correspondantes a regenerer et publier.
- Validation : `npm run generate` puis `npm run check` (code 0 obligatoire), version 2.3.6/build 117 inchangee, aucun APK modifie, aucune suppression.


## CORRECTIF BANDEAU ET REPLI HORS LIGNE — 2026-11-29 — v2.3.7-b118

- Choix retenu par Youssef : corriger le bandeau « Nouveautés » affiché à tort à l'accueil et remplacer « Vérification impossible » par un repli hors ligne honnête dans la section À propos.
- Cause : `showUpdateNotice(manifest, isNew)` affichait `#update-notice` même quand `isNew=false` ; `fetchVersionManifest()` renvoyait `null` si l'API GitHub et le repli raw échouaient (quota 403), ce qui affichait « Vérification impossible ». Les deux états coexistaient : bandeau d'une vérification réussie + message d'échec de la vérification manuelle.
- Correction appliquée dans `mobile/www/js/app.js` : bandeau et compteur masqués quand `isNew=false` ; `manifestFromVersionFile(state.config, 'version-local-hors-ligne')` utilisé comme repli final ; libellé « Hors ligne : version locale vérifiée vX (build N) » dans l'À propos et le toast du bouton manuel. Le bouton « Vérifier les mises à jour » ne dit plus « impossible » sur un simple quota réseau.
- Tests anti-régression ajoutés dans `tests/test_online.py` : `test_b118_bandeau_et_fallback_hors_ligne` et `test_b118_bouton_manuel_ne_dit_plus_impossible_sur_fallback`. Validation : `npm run generate` puis `npm run check` code 0, 74 pytest, 258 règles MD sans doublon, version 2.3.7/118, maintenance=False, aucun Render, RESULTAT SAIN.
- APK signé : `TheGoldenBeast-v2.3.7-b118.apk`, 38 794 143 octets, SHA-256 `23315b047081185cff0321887bfa11fd256360c9363baea79dbcef7b12b19675`. Release GitHub v2.3.7-b118 publiée avec asset conforme (digest vérifié). Versions b107, b108, b113, b114, b115, b116 et b117 conservées.
- Site github.io régénéré depuis `VERSIONS_CENTRALES.json` (source de vérité unique), pages À propos/téléchargements/changelog synchronisées, `beast/version.json` aligné 2.3.7/118 sans maintenance. Aucune suppression.
- Comparaison compilation : Beast = WebView Android + Gradle signé `.jks` ; The Golden Clean Android = Flutter/Dart ; Nettoyeur PC = Python/PyInstaller. La logique de mise à jour est harmonisée (comparaison avant download, libellés explicites, SHA-256), mais les chaînes de compilation restent propres à chaque application.
- Signature GPG : aucune clé privée trouvée dans le dossier, aucun `.asc` inventé ; Golden Clean PC/Android utilisent une signature manuelle avec clé publique, Beast reste signé Android `.jks` + SHA-256 natif jusqu'à fourniture d'une clé privée par Youssef.


## SITE DEDIE THE GOLDEN BEAST — 2026-11-30 — v2.3.7-b118

- Choix retenu par Youssef via le formulaire interactif (regle capitale 258) : creer un espace web dedie a The Golden Beast sur GitHub Pages, separe du site principal de presentation, genere depuis `00_PILOTAGE/VERSIONS_CENTRALES.json`, garder l'Option 2 de mise a jour via le site principal, ajouter un bouton dedie sur le site principal, mettre a jour les documents/README et fournir la procedure GPG locale. Deployment immediate valide.
- Cause : l'ancien lien live `https://yousseftuto14.github.io/beast/` etait une page de demonstration perimee (2.3.1/b112, message de maintenance). Le depot `the-black-beast` n'avait pas de Pages activee ; seul `yousseftuto14.github.io` en avait une.
- Correction appliquee : `site_dedie` = `https://yousseftuto14.github.io/the-golden-beast-site-v2/` dans le manifeste central ; generateur `02_THE_GOLDEN_BEAST/site/build-site-beast.mjs` (base relative lue depuis le manifeste, chemins `/mobile/` reecrits, `version.json` genere sans maintenance) ; 252 fichiers generes dans `02_THE_GOLDEN_BEAST/site-build` et publies dans le depot `the-golden-beast-site-v2` avec arborescence complete (racine, admin, assets, assets/cards, assets/social, audio, css, install, iphone, js, privacy).
- Ancien depot `the-golden-beast-site` : upload initial a plat (245 fichiers, `webkitRelativePath` non conserve par GitHub) ; suppression UI bloquee par le sudo GitHub (code 2FA/email de Youssef). Il reste en ligne mais n'est plus le depot canonique ; le canonique est `the-golden-beast-site-v2`.
- Site principal : `build-site-v2.mjs` et `build-readme.mjs` lisent le manifeste ; boutons « Ouvrir l'espace The Golden Beast » sur l'accueil, la fiche Beast et la page de telechargements ; README du profil et page d'À propos synchronises. Release v2.3.7-b118 et APK inchanges (38 794 143 octets, SHA-256 `23315b047081185cff0321887bfa11fd256360c9363baea79dbcef7b12b19675`), b107 a b117 conserves.
- Validation : `npm run generate` OK puis `npm run check` code 0 (74 pytest, 258 regles MD sans doublon, version 2.3.7/118, maintenance=False, aucun Render, RESULTAT SAIN). Pages GitHub activee sur `main` / `(root)` ; URL `https://yousseftuto14.github.io/the-golden-beast-site-v2/` repond HTTP 200 et `version.json` distant est 2.3.7/118 sans maintenance. Clone public : 252 fichiers, contenu identique au local apres normalisation CRLF (NORMALIZED_DIFF_TOTAL=0).
- Procedure GPG locale documentee dans `00_PILOTAGE/PROCEDURE_GPG_LOCALE.md` : aucune cle privee lue/stockee, aucun `.asc` invente ; Beast reste signe Android `.jks` + SHA-256 natif jusqu'a fourniture de la cle privee par Youssef.


## OPTION A - LANCEMENT GLOBAL THE GOLDEN BEAST - 2026-11-30 - v2.3.7-b118

- Choix de Youssef : Option A - lancement global pour The Golden Beast (modernisation Flutter/Dart, mises a jour APK a deux choix comme Golden Clean, eradication totale de Render, site GitHub complet, nettoyage des sources). Travaux localement en cours : aucun deploiement ni publication effectue.
- Perimetre strict et exclusif : uniquement les 8 fichiers de pilotage/suivi autorises (DOCUMENTATION_TOTALE.md, DOCUMENTATION_SUIVI_AGENT.md, MEMOIRE_CONVERSATIONS.md et data/agent_suivi.json dans 00_PILOTAGE et 02_THE_GOLDEN_BEAST/source). Aucun autre fichier ni autre projet touche ; aucun git push, aucun deploiement Render ni publication externe avant validation explicite de Youssef.
- Execution en 13 lots disjoints et sequentiels, priorite locale, sans casser ni deplacer un module deja valide. Regle capitale 258 appliquee : toute suggestion est presentee via un formulaire interactif a selection multiple reellement cochable, jamais sous forme de cases Markdown non cliquables ; aucune suggestion imposee ni pre-cochee.
- Regle capitale 259 ajoutee : protocole de lancement global Option A sous perimeter strict, consigne dans DOCUMENTATION_TOTALE.md avant le SOMMAIRE dans les deux copies.
- Render : eradication totale des references actives ; les mentions historiques de deploiement Render sont conservees et explicitement marquees inactives, sans effacer l'historique append-only.
- Cible technique : Flutter/Dart comme plateforme de reference ; mise a jour a deux choix (comparaison avant download, libelles explicites, SHA-256) harmonisee avec Golden Clean ; site dedie v2 canonique `the-golden-beast-site-v2` comme source de verite.
- Version 2.3.7 / build 118 inchangee. Un seul backup miroi robocopy ... /MIR vers `C:\Users\youssef\Desktop\The Black Beast - SAUVEGARDE` apres reussite des controles locaux (npm run generate puis npm run check, code 0). Etat : travail local en cours, non deploye.


## NOTE APPEND-ONLY — 2026-11-30 — A_DEPLOYER.zip

`A_DEPLOYER.zip` et `TheBlackBeast-v1.4.0.aab` ont ete archives le 2026-11-30 dans
`02_THE_GOLDEN_BEAST/source/_NETTOYAGE_ARCHIVE/2026-11-30/` (rien supprime, hachis journalise).
Les anciennes instructions des lignes 645 et 671 qui demandaient d'extraire `A_DEPLOYER.zip`
sont donc obsoletees : utiliser exclusivement les APK des GitHub Releases et le generateur
`02_THE_GOLDEN_BEAST/site/build-site-beast.mjs` comme source de verite.


## OPTION A - BUILD 119 - FLUTTER/DART NATIF — 2026-11-30 — v2.3.8-b119

- Choix utilisateur (formulaire interactif, regle 258) : Option A, lancement global complet de The Golden Beast, 100 % local d'abord, aucun push/publication sans validation explicite.
- 13 lots paralleles a perimetres disjoints executes : Flutter/Dart, pont Java/Kotlin, JS, interface, eradication Render, docs append-only, site dedie, portail, manifeste, nettoyage source, admin/modales, tests, plan de sauvegarde. Aucun lot n'a touche a The Golden Clean, Nettoyeur PC ou a un projet externe.
- Cause racine traitee : l'APK distribue etait WebView/Java embarquant `mobile/www`, pas une application Flutter/Dart ; le site liveRender/historique etait perime ; la mise a jour pouvait afficher des etats faux et ouvrir le site en repli. Le backend n'est plus une dependance : tout est local/GitHub Pages/Releases.
- Correction appliquee : application Flutter/Dart offline-first complete (`flutter_app/**`), 5 ecrans, identite doree animee, noms de cartes francais, deux choix cote a cote (installation directe avec progression 0-100 %, taille + SHA-256, permission sources inconnues ; lien github.io/Releases), libelles « à jour / nouvelle version » honnetes et repli hors ligne sans faux bandeau. Pont Kotlin ajoute dans `flutter_app/android/**` avec MethodChannel `com.youssef.the_golden_beast/install` et FileProvider `com.youssef.the_golden_beast.fileprovider`. Pont WebView `mobile/android/**/java` durci (BridgeJson, UpdateController, FlutterUpdateChannel), sans exposer tokens/URLs dans les erreurs.
- Eradication Render active : `render.yaml` stub inerte, `wsgi.py` local uniquement, `server_communaute.py` placeholder, `Dockerfile` local, docstrings/scripts locaux ; les mentions historiques append-only restent avec note « non actif ». Aucun appel actif `onrender.com` dans le code livre.
- Version : bump local 2.3.8 / build 119, tag v2.3.8-b119. APK Flutter signe : `TheGoldenBeast-v2.3.8-b119.apk`, 47 557 973 octets, SHA-256 `d4e895850cfb822eb81bed0fb7dc1f9eee59c8211f78a3aea4eccf95ce79ca35`. Ancien b118 (38 794 143 o, `23315b04…`) ajoute a l'historique ; b107, b108, b113, b114, b115, b116, b117, b118 conserves. Aucune suppression aveugle : 2 archives de 62 862 287 o journalisees dans `source/_NETTOYAGE_ARCHIVE/2026-11-30/JOURNAL_NETTOYAGE_BEAST.csv`.
- Site : `the-golden-beast-site-v2` regenere depuis le manifeste central (252 fichiers, 186 cartes), portail github.io et README du profil alignes, regle 259 ajoutee avant `## SOMMAIRE`, regle 258 preservee. Aucun depot/suppression/publique effectue pendant cette phase locale.
- Verifications locales : flutter analyze 0 issue, flutter test 19/19, flutter build apk --release reussi (252,9 s), py_compile OK, 81 pytest verts, node --check OK, check-links bad=0 avant bump. Validation finale npm run generate/check et verifier-chaine a rejouer apres fusion.
- Etat : LOCAL UNIQUEMENT. Aucun git push, aucune release/APK publiee, aucune Pages activee, aucun Edge/CDP, aucun PAT affiche ou stocke. Une seule sauvegarde miroir prevue vers `C:\Users\youssef\Desktop\The Black Beast - SAUVEGARDE` apres validation utilisateur.


## SIGNATURE GPG DEDIEE — 2026-11-30 — v2.3.8-b119

- Choix de Youssef : generer une cle dediee The Golden Beast (impossible de fournir une cle privee : secret absent de la machine, aucune cle correspondant a l'empreinte Golden Clean DE5E0B88... n'etait disponible).
- Cle generee localement dans `%APPDATA%\The Golden Beast\gpg-signing` (hors du projet, jamais affichee ni stockee dans le depot) : empreinte `8762138D93B309C4A5ABA346F5E7BB77B6025E21`, signataire `The Golden Beast <yousseftuto14@users.noreply.github.com>`.
- Cle publique exportee `TheGoldenBeast-public-key.asc` (7 992 octets) et signature detachee `TheGoldenBeast-v2.3.8-b119.apk.asc` (833 octets). Verification locale : `gpg --verify` -> Good signature.
- Publication prevue dans la release v2.3.8-b119 avec l'APK, le .asc et la cle publique, comme Golden Clean PC/Android. Aucune signature inventee.


## OPTION A PHASE 2 — 2026-11-30 — v2.3.8-b119

- Consigne protocolaire @2115@ et choix utilisateur @2118@ : Option A confirmee. Architecture connectee de type Clash Royale avec maintenance controlee par le proprietaire, reintegration complete du contenu V2 dans Flutter, logos et graphisme, separation stricte developpeur/membre, mise a jour APK a deux choix, zero Render / 100 % GitHub, 13 sous-agents disjoints, local-first, un seul miroir robocopy apres validation.
- Regle capitale 260 ajoutee avant `## SOMMAIRE` dans les deux `DOCUMENTATION_TOTALE.md` : elle complete les regles 258 et 259 sans les effacer ni les remplacer.
- Maintenance proprietaire : Youssef garde la main sur les releases GitHub, le manifeste de version, les bascules de maintenance et toute publication ; l'agent prepare, verifie et consigne localement, sans publier ni modifier les droits sans validation explicite.
- Reintegration V2 : cartes, noms francais, ecrans, assets et reglages deja valides reinjectes dans l'application Flutter/Dart comme source de verite unique ; le WebView/Java historique reste hors cible active, son historique append-only etant preserve.
- Identite visuelle : logos, icones, palette doree et graphisme harmonises entre l'APK Flutter, le site dedie `the-golden-beast-site-v2` et le profil GitHub ; aucun asset invente ni artefact genere modifie a la main.
- Separation dev/membre : canaux, roles, droits et vues etanches ; aucun croisement de compte, aucun token, mot de passe ou cle privee affiche, stocke ou invente.
- Mise a jour APK a deux choix : comparaison cote a cote avant telechargement, installation directe avec progression reelle 0-100 %, taille et SHA-256 verifies, repli GitHub Releases ; libelles « à jour / nouvelle version » honnetes et aucun faux etat hors ligne.
- Zero Render / 100 % GitHub : aucune dependance Render active ; distribution exclusivement via GitHub Releases et GitHub Pages, les mentions Render historiques etant conservees et marquees inactives.
- 13 lots disjoints : un sous-agent par lot, perimetres independants et aucun chevauchement ; aucun lot ne touche The Golden Clean, Nettoyeur PC, le site principal ni un projet externe.
- Local-first : aucune operation externe, aucun git push, aucun deploiement Render, aucune publication, aucun Edge/CDP ni PAT manipule ; une seule sauvegarde miroi `robocopy ... /MIR` vers `C:\Users\youssef\Desktop\The Black Beast - SAUVEGARDE` apres reussite des controles locaux.
- Verifications locales : huit fichiers du perimetre uniquement, UTF-8 sans BOM et LF conserves, JSON valide, regles 1 a 260 contigues et sans doublon.
- Etat : TRAVAIL LOCAL UNIQUEMENT. Aucun deploiement, aucune release publiee, aucune Pages activee, aucune signature ou cle divulguee.


## PHASE 2 OPTION A - BUILD 120 - MAINTENANCE PROPRIETAIRE ET CONTENU V2 — 2026-11-30 — v2.3.9-b120

- Choix utilisateur (formulaire interactif, regle 258) : Option A, lancement global de la phase 2, 100 % local d'abord, aucun push/publication sans validation explicite.
- Cause traitee : la maintenance etait l'ancien contrat Render (cle `maintenance`, message vide, aucun contrôle propriétaire) ; le contenu V2 (decks/strategies, arenes/tournois temps reel, communaute/chat/medias, profil/clan) n'existait pas dans l'application Flutter ; l'onglet Admin etait visible par tous les membres.
- Correction appliquee : `MaintenanceState`/`MaintenanceService` avec controle proprietaire (activer/desactiver, message « The Golden Beast » sans le nom du profil, verrouillage des membres, owner bypass, cache local honnete, manifeste GitHub en lecture seule, aucun Render) ; `MaintenanceGate` et `MaintenanceLockScreen` plein ecran ; espace developpeur isole par `DevGateService` (flag compile-time GB_DEV, defaut false en release) et `DeveloperOnly` ; ecran `SettingsScreen` exclusivement membre (apparence systeme/clair/sombre via ThemePreference, verification des mises a jour, A propos public).
- Contenu V2 reintegre : `DecksData` (11 archetypes, 8 cartes et 8 variantes chacun) et ecrans Decks/Detail avec cycle, deuxieme strategie, synergies, conseils et meta ; `LiveMatchService` (8 cases, choix/verrouillage/expulsion, clignotement vert 1,5 s, couronne en finale) avec ecrans Arenas/Tournois ; noms de cartes francais (123 cles) et identite doree animee conserves.
- Mise a jour APK comme The Golden Clean : bouton de verification, libelles « à jour / nouvelle version disponible », deux choix cote a cote (choix 1 = installation directe avec progression octets reelle 0-100 %, taille + SHA-256 incrementeaux, permission sources inconnues ; choix 2 = site github.io en premier puis GitHub Releases en lien secondaire), aucun repli navigateur automatique sur erreur.
- Cablage parent : `app.dart` (pages et destinations conditionnees au gate, MaintenanceGate, MaintenanceService.initialize/dispose, ValueListenableBuilder<ThemeMode>), `main.dart` (`await ThemePreference.load()`), remplacement de `AppTheme.deepGold` par `AppTheme.goldText(context)` pour le contraste. Ponts natifs durcis (`BridgeJson`, `UpdateController`, `FlutterUpdateChannel`, `getMaintenanceState()`) sans secret ni URL exposee.
- Version : bump local 2.3.9 / build 120, tag v2.3.9-b120. APK Flutter signe : `TheGoldenBeast-v2.3.9-b120.apk`, 51 754 533 octets, SHA-256 `baa0dd58bb16d6bcc3a6fb1036ae42f87b2e601ab6ac0d2cb9a8f928468ac3ad`. b119 (47 557 973 o, `d4e89585...`) ajoute a l'historique ; b107, b108, b113 a b119 conserves.
- Site : `the-golden-beast-site-v2` regenere (252 fichiers, 186 cartes, historique 9 entrees, section FONCTIONS REINTEGREES), portail github.io, README du profil et beast-readme alignes ; deux liens 404 herites du live (`/privacy/`, youtube) absents des pages locales regenerees.
- Regles : 258 (formulaire interactif reellement cochable) et 260 (protocole phase 2) actives ; 260 regles MD contigues et sans doublon. Aucune modification de The Golden Clean ni du Nettoyeur PC.
- Verifications locales : flutter analyze « No issues found », flutter test 29/29 verts, flutter build apk --release reussi (133,1 s), npm run generate OK et npm run check code 0 (88 pytest, lint 54, version 2.3.9/120, maintenance False, mode autonome, deploy_ready synchronise, RESULTAT SAIN), node --check OK.
- Etat : LOCAL UNIQUEMENT. Aucun git push, aucune release/APK publiee, aucune Pages activee, aucun Edge/CDP, aucun PAT affiche ou stocke. Seule la sauvegarde miroir et la synchronisation distale restent a valider par Youssef.


## SIGNATURE GPG DEDIEE - BUILD 120 — 2026-11-30 — v2.3.9-b120

- APK `TheGoldenBeast-v2.3.9-b120.apk` (51 754 533 octets, SHA-256 `baa0dd58bb16d6bcc3a6fb1036ae42f87b2e601ab6ac0d2cb9a8f928468ac3ad`) signe avec la cle dediee The Golden Beast (empreinte `8762138D93B309C4A5ABA346F5E7BB77B6025E21`), homedir `%APPDATA%\The Golden Beast\gpg-signing`, hors projet.
- Fichier cree : `TheGoldenBeast-v2.3.9-b120.apk.asc` (833 octets) ; `gpg --verify` = Good signature from « The Golden Beast <yousseftuto14@users.noreply.github.com> » [ultimate]. Cle privee jamais lue, affichee ou stockee dans le projet ; aucun `.asc` invente.
- La clé publique `TheGoldenBeast-public-key.asc` reste la meme (empreinte identique), prete a etre republiee avec la release.
