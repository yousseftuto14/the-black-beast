"""Cache local JSON, best-effort, avec expiration (TTL).

Le cache n'est jamais critique : toute erreur de lecture/écriture est
silencieusement ignorée afin de ne jamais faire échouer une requête API.
"""

from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path
from typing import Any


class FileCache:
    """Cache fichier simple indexé par une clé textuelle."""

    def __init__(self, directory: Path | str, ttl_seconds: int = 3600, enabled: bool = True) -> None:
        self.directory = Path(directory)
        self.ttl = int(ttl_seconds)
        self.enabled = enabled

    def _path_for(self, key: str) -> Path:
        digest = hashlib.sha256(key.encode("utf-8")).hexdigest()
        return self.directory / f"{digest}.json"

    def get(self, key: str) -> Any | None:
        """Retourne la donnée mise en cache ou ``None`` si absente/expirée."""
        if not self.enabled:
            return None

        path = self._path_for(key)
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError, TypeError):
            return None

        if time.time() - float(payload.get("cached_at", 0)) > self.ttl:
            self._discard(path)
            return None

        return payload.get("data")

    def set(self, key: str, data: Any) -> None:
        """Écrit la donnée dans le cache (opération best-effort)."""
        if not self.enabled:
            return

        try:
            self.directory.mkdir(parents=True, exist_ok=True)
            path = self._path_for(key)
            payload = {"key": key, "cached_at": time.time(), "data": data}
            tmp = path.with_name(path.name + ".tmp")
            tmp.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            tmp.replace(path)
        except (OSError, TypeError, ValueError):
            # Un cache corrompu ou non accessible ne doit pas casser l'app.
            return

    def clear(self) -> int:
        """Supprime toutes les entrées et retourne leur nombre."""
        if not self.directory.exists():
            return 0
        count = 0
        for path in self.directory.glob("*.json"):
            self._discard(path)
            count += 1
        return count

    def stats(self) -> dict[str, int]:
        if not self.directory.exists():
            return {"entries": 0, "size_bytes": 0}
        paths = list(self.directory.glob("*.json"))
        return {
            "entries": len(paths),
            "size_bytes": sum(p.stat().st_size for p in paths if p.exists()),
        }

    @staticmethod
    def _discard(path: Path) -> None:
        try:
            path.unlink(missing_ok=True)
        except OSError:
            pass
