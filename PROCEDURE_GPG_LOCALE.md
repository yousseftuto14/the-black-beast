# Procédure GPG locale — signature de l'APK The Golden Beast

## Principe

- La **clé privée** GPG ne quitte jamais votre machine et n'est jamais lue, copiée ni stockée par l'agent.
- La **clé publique** (`.asc`) peut être publiée avec l'APK ; les membres peuvent vérifier l'authenticité.
- Golden Clean PC et Android publient déjà `.exe`/`.apk` + `.asc` + clé publique. The Golden Beast publie aujourd'hui un APK signé Android (`.jks`) avec vérification SHA-256 native, mais **aucun `.asc` GPG** tant que la clé privée n'est pas fournie.
- Aucune signature GPG n'est inventée : publier sans `.asc` est préférable à une fausse signature.

## Procédure à exécuter par vous, localement

1. Si vous possédez déjà une clé GPG (par exemple celle utilisée pour Golden Clean, empreinte `DE5E0B8823480D26ED4573B877432C7527C78345`), exportez UNIQUEMENT la clé publique :

   ```powershell
   gpg --armor --export DE5E0B8823480D26ED4573B877432C7527C78345 > TheGoldenBeast-public-key.asc
   ```

2. Signez l'APK (detached signature) sans afficher la clé privée :

   ```powershell
   gpg --armor --detach-sign --local-user DE5E0B8823480D26ED4573B877432C7527C78345 --output TheGoldenBeast-v2.3.7-b118.apk.asc "02_THE_GOLDEN_BEAST\source\TheGoldenBeast-v2.3.7-b118.apk"
   ```

3. Vérifiez localement :

   ```powershell
   gpg --verify TheGoldenBeast-v2.3.7-b118.apk.asc "02_THE_GOLDEN_BEAST\source\TheGoldenBeast-v2.3.7-b118.apk"
   ```

4. Ajoutez les deux fichiers `.apk.asc` et `TheGoldenBeast-public-key.asc` à la release GitHub `v2.3.7-b118`, puis mettez à jour le manifeste central avec l'empreinte et le lien `.asc`.

Si vous n'avez pas encore de clé privée GPG, générez-la localement avec `gpg --full-generate-key`, puis exportez seulement la clé publique. Ne communiquez jamais la phrase secrète ni la clé privée à l'agent.
