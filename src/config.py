"""Configuration centralisée.

Les valeurs sont lues depuis l'environnement et/ou le fichier ``.env`` à
l'importation du module. Aucun secret n'est codé en dur : seul le modèle
``.env.example`` est versionné.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
ENV_PATH = BASE_DIR / ".env"

# Charge .env sans écraser les variables déjà définies dans l'environnement.
load_dotenv(ENV_PATH, override=False)


def _as_int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except (TypeError, ValueError):
        return default


def _as_float(name: str, default: float) -> float:
    try:
        return float(os.getenv(name, str(default)))
    except (TypeError, ValueError):
        return default


def _as_bool(name: str, default: bool) -> bool:
    return os.getenv(name, str(default)).strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    """Tous les réglages de l'application."""

    api_token: str
    base_url: str
    timeout: float
    max_retries: int
    cache_enabled: bool
    cache_dir: Path
    cache_ttl: int

    @property
    def has_token(self) -> bool:
        return bool(self.api_token and not self.api_token.startswith("votre_token"))


def load_settings() -> Settings:
    """Construit :class:`Settings` depuis l'environnement courant."""
    cache_dir = Path(os.getenv("CR_CACHE_DIR", str(BASE_DIR / ".cache")))
    if not cache_dir.is_absolute():
        cache_dir = BASE_DIR / cache_dir

    return Settings(
        api_token=os.getenv("CR_API_TOKEN", "").strip(),
        base_url=os.getenv("CR_API_BASE_URL", "https://api.clashroyale.com/v1").rstrip("/"),
        timeout=_as_float("CR_TIMEOUT", 10.0),
        max_retries=max(0, _as_int("CR_MAX_RETRIES", 3)),
        cache_enabled=_as_bool("CR_CACHE_ENABLED", True),
        cache_dir=cache_dir,
        cache_ttl=max(0, _as_int("CR_CACHE_TTL", 3600)),
    )


# Instance partagée (rechargée explicitement si besoin via load_settings()).
settings = load_settings()
