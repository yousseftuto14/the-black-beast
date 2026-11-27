import { spawnSync } from "node:child_process"
import { existsSync, readFileSync } from "node:fs"
import { resolve } from "node:path"

const root = process.cwd()
const pkgPath = resolve(root, "package.json")
const scripts = existsSync(pkgPath)
  ? JSON.parse(readFileSync(pkgPath, "utf8")).scripts ?? {}
  : {}

const steps = [
  ["generate", "Régénération (base de données, pages, types)"],
  ["build", "Construction du site"],
  ["lint", "Analyse statique"],
  ["test", "Tests"],
].filter(([name]) => scripts[name])

if (steps.length === 0) {
  console.error(
    "Aucun script npm generate/build/lint/test trouvé dans package.json. " +
      "Ajoutez au moins 'check': 'node scripts/check.mjs' et un script de génération."
  )
  process.exit(1)
}

for (const [name, label] of steps) {
  console.log(`\n=== ${label} : npm run ${name} ===`)
  const result = spawnSync("npm", ["run", name], {
    cwd: root,
    stdio: "inherit",
    shell: true,
  })
  if (result.status !== 0) {
    console.error(`\nÉCHEC : npm run ${name} (code ${result.status ?? result.signal})`)
    process.exit(result.status || 1)
  }
}

console.log("\nOK : toutes les vérifications sont passées.")
