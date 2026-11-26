"""Récupère les noms de cartes en français depuis l'API officielle Clash Royale."""
import json
import re
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENV = ROOT / ".env"
OUT = ROOT / "mobile" / "www" / "js" / "french.js"

token = ""
for line in ENV.read_text(encoding="utf-8").splitlines():
    if line.startswith("CR_API_TOKEN="):
        token = line.split("=", 1)[1].strip()
if not token:
    raise SystemExit("CR_API_TOKEN absent de .env")

url = "https://api.clashroyale.com/v1/cards?limit=2000&locale=fr"
req = urllib.request.Request(url, headers={"Authorization": "Bearer " + token})
with urllib.request.urlopen(req, timeout=30) as response:
    cards = json.loads(response.read().decode("utf-8"))["items"]

def key(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")

existing = {}
if OUT.exists():
    text = OUT.read_text(encoding="utf-8")
    for k, v in re.findall(r'["\']([a-z0-9_]+)["\']\s*:\s*["\']([^"\']+)["\']', text):
        existing[k] = v

for card in cards:
    name = card.get("name", "")
    if not name:
        continue
    k = key(name)
    existing[k] = name
    for form in ("evo", "hero"):
        for alt in card.get("altNames", []):
            a = key(alt)
            if a:
                existing[a] = alt

body = "window.CR_FR = " + json.dumps(existing, ensure_ascii=False, indent=2, sort_keys=True) + ";\n"
OUT.write_text(body, encoding="utf-8")
print("noms français:", len(existing), "depuis API:", len(cards))
