# Audio local embarqué (règle 128)

La piste d'ambiance est fournie une seule fois dans le projet :

- musique d'ambiance : `mobile/www/audio/golden-beast-ambient.weba`, lecture relative `audio/golden-beast-ambient.weba` depuis `index.html`
- son court de fin de mise à jour (règle 143) : `mobile/www/audio/update-complete.wav`, lecture relative `audio/update-complete.wav` via `CRSound.updateDone()`, avec repli Web Audio intégré si la lecture locale est refusée
- Android : `mobile/android/app/build.gradle` déclare `assets.srcDirs = ['../../www']`, donc les deux fichiers sont copiés dans `assets/audio/` de l'APK sans téléchargement réseau.

La documentation Android officielle (`developer.android.com/guide/topics/resources/providing-resources`) confirme que `assets/` et `res/raw/` sont des ressources locales de l'application. Aucun flux réseau, aucun re-téléchargement à chaque lecture : le forfait 4G des membres et clients n'est pas consommé par la musique déjà présente dans l'APK.

`scripts/build.py` vérifie maintenant la présence des deux fichiers audio et la configuration `assets.srcDirs` avant de valider un build local.
