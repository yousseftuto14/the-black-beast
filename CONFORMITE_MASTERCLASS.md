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
