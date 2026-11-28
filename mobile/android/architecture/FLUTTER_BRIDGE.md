# Passation Web → Flutter (The Golden Beast)

Document de préparation uniquement. Aucun code Flutter n'est compilé ici, aucun
backend ni contrat serveur n'est modifié.

## 1. Ce qui vient du Web

Les écrans vanilla JS de `mobile/www/` restent la source de vérité fonctionnelle.
Une future application Flutter peut les réutiliser tels quels dans un
`WebView` (plateforme Android existante) avant une migration progressive.

Scripts chargés dans `mobile/www/index.html` :

| Fichier | Rôle |
| --- | --- |
| `js/data.js`, `js/icons.js`, `js/french.js` | catalogue, icônes, traductions |
| `js/engine.js` | règles de génération et d'analyse (mirroir de `src/`) |
| `js/sounds.js` | piste locale `audio/golden-beast-ambient.weba` et clics Web Audio |
| `js/app.js` | contrôleur principal, bridge `window.App` |
| `js/gb-core.js` | préférences, thème, recherche, audio/update |
| `js/gb-decks.js`, `js/gb-arena.js`, `js/gb-dev.js` | outils decks, arènes, développeur |

## 2. Préférences : clés partagées

Toutes les préférences sont dans `localStorage` et doivent être recopiées dans
`SharedPreferences` côté Flutter (les clés conservent exactement le même nom).

| Clé | Valeurs | Équivalent Flutter suggéré |
| --- | --- | --- |
| `cr_theme` | `royale-dark`, `light`, `golden` (défaut) | `ThemeMode`/`ColorScheme` personnalisé |
| `cr_font_scale` | `90`, `100`, `110` | `MediaQuery.textScaleFactor` (0.9 / 1.0 / 1.1) |
| `cr_contrast` | `normal`, `high` | `ThemeData` à fort contraste |
| `cr_reduce_motion` | `on`, `off` | `AccessibilityFeatures.reduceMotion` / animations désactivées |
| `cr_sound_prefs` | JSON `{sfx, music, volume, ambiance}` | service audio local identique |
| `cr_seen_version` | version déjà vue | état « mise à jour vue » |

Les classes `body` correspondantes sont : `font-90`, `font-100`, `font-110`,
`contrast-high`, `reduce-motion`, `member-preview`, `align-grid`, et
`body[data-theme="…"]`. En Flutter, chacune devient un paramètre de thème ou un
`InheritedWidget`, jamais une modification de géométrie des composants.

## 3. Données locales des outils

| Clé | Contenu | Migration Flutter |
| --- | --- | --- |
| `cr_deck_favorites` | tableau de signatures de decks | base locale (Hive/SQLite) |
| `cr_deck_history` | historique des decks générés | base locale |
| `cr_deck_notes` | `{signature: note}` | base locale |
| `cr_arena_registrations`, `cr_amr_registrations` | `{nick, status, at}` | base locale, jamais envoyée automatiquement |
| `cr_standings_sim` | `[{name, points}]` | simple liste locale de simulation |
| `cr_checkpoints` | `[{at, note}]` | journal local développeur |
| `cr_rect_selection` | JSON de coordonnées | mécanisme d'annotation à remplacer par un geste Flutter |

## 4. Audio

La piste est strictement locale : `audio/golden-beast-ambient.weba`. Le pont
`window.CRSound` expose `setMusic`, `setSfx`, `setVolume`, `isMusicOn`,
`isSfxOn`, `getTrack` et les aperçus `clickSoft/clickTap/clickChime/clickTick/
clickToggle`. En Flutter, conserver le même fichier dans les assets et
implémenter une interface équivalente ; aucun streaming réseau ne doit être
ajouté. L'icône 🎵 reste normale au repos et n'est animée que pendant l'écoute ou
l'ouverture du panneau (`body` / état Flutter correspondant). L'icône redevient normale à la fermeture.

## 5. Navigation et recherche

`window.App.go('home'|'analyze'|'decks'|'tournaments'|'arena'|'online'|'about')`
est le point d'entrée unique. La recherche universelle (`#universal-search`)
construit son index à partir de `CR_ICONS`, `CR_DATA`, `STRATEGY_GUIDE` et des
decks générés. En Flutter, remplacer la recherche DOM par un `SearchDelegate`
alimenté par les mêmes sources, puis conserver le comportement « clic = écran +
surlignage ».

## 6. Contraintes à préserver

- Géométrie du flux développeur : `right 14px`, `top 108px`, `z-index 120`,
  `width min(340px, calc(100vw - 28px))`, `max-height calc(100dvh - 124px)`.
- Barre supérieure droite bleu marine et repère fixe « RS Professionnel ».
- Règles officielles de deck : 8 cartes, 2 évolutions, 2 héros, 1 champion,
  3 cartes spéciales au maximum.
- Liens Clash Royale officiels générés par `linkForKeys` / `deckLinkFor`.
- Aucune action destructive sans confirmation ; aucune donnée locale n'est
  poussée vers le serveur sauf les actions AMR développeur explicites.
