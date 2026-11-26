# Bonnes pratiques retenues — The Golden Beast / The Beast

Synthèse de la recherche web (web.dev, MDN, Android Developers, Chrome 144, PWA Production Checklist) adaptée au projet. Aucun code tiers n'a été copié ; seules des méthodes vérifiées ont été retenues.

## Mises à jour web / PWA

- Le service worker doit changer à chaque version (`blackbeast-vX`) : c'est le mécanisme primordial de détection. Le projet le fait via `scripts/publish_release.py`.
- `registration.update()` est appelé au chargement et au retour sur l'onglet (`visibilitychange`) : les onglets longuement ouverts ne restent pas figés sur une ancienne version.
- Une notification visible est préférable à un rechargement brutal : bouton « Mise à jour disponible » + `navigator.setAppBadge(1)` pour un point sur l'icône installée, puis `clearAppBadge()` après mise à jour.
- Le rechargement ne doit jamais rester bloqué : progression calculée sur `Date.now()`, watchdogs à `DURATION+600 ms` et `DURATION+2500 ms`.
- La stratégie réseau d'abord est conservée pour l'interface ; les icônes de cartes sont précachées (`sw-icons.js`, 186 images) et le cache est régénéré à chaque version.

## Identité (nom / icône)

- Android : l'icône et le libellé du lanceur sont des ressources natives compilées dans l'APK. Ils changent uniquement en installant un APK avec le **même `applicationId`** et la **même signature**, et un `versionCode` supérieur. Le Play Store le fait automatiquement ; hors store, l'installation est nécessaire.
- PWA : Chrome sur Android (WebAPK) met à jour le nom/l'icône selon son propre algorithme ; Safari et les autres navigateurs exigent une réinstallation. Un changement d'`id` dans le manifest créerait une nouvelle application : ne jamais le modifier.
- Conclusion appliquée : une seule application, même paquet, même signature ; téléchargement en arrière-plan via `DownloadManager` et notification système, puis installation sur place.

## Accessibilité et ergonomie (WCAG 2.2 AA)

- Pas de zoom désactivé, cibles tactiles ≥ 24×24 px, focus jamais masqué par l'en-tête ou la barre de navigation.
- Les changements de statut (connexion, synchronisation, mise à jour) sont annoncés via `aria-live`, pas seulement par la couleur.
- `prefers-reduced-motion` est respecté : les animations dorées sont désactivées pour les utilisateurs sensibles au mouvement.
- Les boutons d'installation/de mise à jour ont un nom accessible et restent utilisables au clavier.

## Méthode de vérification

1. `python scripts/quality_check.py` (agrège `icon_check.py` et `boot_check.py` + invariants statiques).
2. `node --check` sur les fichiers JS modifiés.
3. `python -m pytest -q` et `python -m py_compile`.
4. Comparaison `/api/version` local (127.0.0.1:5001) et Render.
5. Audit navigateur : erreurs console, débordements, cadrage, responsive.
6. Une seule sauvegarde `robocopy /MIR`, vérifiée par `/L`.
