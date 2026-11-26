"""Client de l'API officielle Clash Royale.

Responsabilités : construction des URLs, authentification Bearer, gestion
des codes d'erreur (400/401/403/404/429/5xx), retry avec backoff et cache
local. Aucune logique métier ici.
"""

from __future__ import annotations

import re
import time
from typing import Any
from urllib.parse import quote

import requests

from ..config import Settings, settings as default_settings
from .cache import FileCache
from .exceptions import (
    APIError,
    AuthenticationError,
    ForbiddenIPError,
    InvalidTagError,
    NetworkError,
    PlayerNotFoundError,
    RateLimitError,
)


class ClashRoyaleClient:
    """Accès typé et résilient aux endpoints ``/v1`` de Clash Royale."""

    TAG_RE = re.compile(r"^#[0-9A-Z]{3,12}$")

    def __init__(
        self,
        config: Settings | None = None,
        cache: FileCache | None = None,
        session: requests.Session | None = None,
        sleeper=time.sleep,
    ) -> None:
        self.config = config or default_settings
        if not self.config.api_token:
            from .exceptions import ConfigurationError

            raise ConfigurationError(
                "CR_API_TOKEN manquant : copiez .env.example vers .env et renseignez votre token."
            )
        self.cache = cache if cache is not None else FileCache(
            self.config.cache_dir,
            ttl_seconds=self.config.cache_ttl,
            enabled=self.config.cache_enabled,
        )
        self.session = session or requests.Session()
        self._sleeper = sleeper

    # ------------------------------------------------------------------ tags
    def normalize_tag(self, tag: str) -> str:
        """Normalise ``tag`` en ``#ABCDE`` et valide le format."""
        cleaned = "".join(ch for ch in str(tag).strip().upper() if not ch.isspace())
        if not cleaned.startswith("#"):
            cleaned = "#" + cleaned
        if not self.TAG_RE.match(cleaned):
            raise InvalidTagError(
                f"Tag joueur invalide : {tag!r}. Format attendu : # suivi de 3 à 12 chiffres/lettres majuscules."
            )
        return cleaned

    @staticmethod
    def _encode_tag(tag: str) -> str:
        # '#' doit être encodé en %23 dans le chemin de l'URL.
        return quote(tag, safe="")

    # -------------------------------------------------------------- requêtes
    def _request(self, path: str, cache_key: str | None = None) -> Any:
        url = f"{self.config.base_url}/{path.lstrip('/')}"
        headers = {
            "Authorization": f"Bearer {self.config.api_token}",
            "Accept": "application/json",
        }

        if cache_key and (cached := self.cache.get(cache_key)) is not None:
            return cached

        last_error: Exception | None = None
        for attempt in range(self.config.max_retries + 1):
            try:
                response = self.session.get(
                    url, headers=headers, timeout=self.config.timeout
                )
            except requests.RequestException as exc:
                last_error = exc
                if attempt < self.config.max_retries:
                    self._sleeper(min(2**attempt, 8))
                    continue
                raise NetworkError(f"Impossible de contacter l'API : {exc}") from exc

            status = response.status_code

            if status == 200:
                try:
                    data = response.json()
                except ValueError as exc:
                    raise APIError("Réponse JSON invalide reçue de l'API.", status) from exc
                if cache_key:
                    self.cache.set(cache_key, data)
                return data

            if status == 400:
                raise InvalidTagError("Requête refusée par l'API (tag ou paramètre invalide).",)
            if status == 401:
                raise AuthenticationError("Token API invalide (HTTP 401). Vérifiez CR_API_TOKEN.")
            if status == 403:
                raise ForbiddenIPError(
                    "Accès interdit (HTTP 403) : vérifiez que votre IP est autorisée sur developer.clashroyale.com."
                )
            if status == 404:
                raise PlayerNotFoundError("Joueur introuvable (HTTP 404). Vérifiez le tag.")
            if status == 429:
                raw = response.headers.get("Retry-After", "")
                try:
                    retry_after = float(raw) if raw else float(2**attempt)
                except ValueError:
                    retry_after = float(2**attempt)
                if attempt < self.config.max_retries:
                    self._sleeper(min(max(retry_after, 0), 30))
                    continue
                raise RateLimitError(
                    "Limite de requêtes atteinte (HTTP 429). Réessayez plus tard.", retry_after
                )
            if 500 <= status < 600:
                last_error = APIError(f"Erreur serveur {status}.", status)
                if attempt < self.config.max_retries:
                    self._sleeper(min(2**attempt, 8))
                    continue
                raise APIError(f"Erreur serveur {status} après {attempt + 1} tentative(s).", status)

            raise APIError(f"Erreur HTTP inattendue {status}.", status)

        raise APIError(f"Échec de la requête : {last_error}")

    # ------------------------------------------------------------- endpoints
    def get_cards(self) -> list[dict[str, Any]]:
        """Catalogue complet des cartes (accepte liste ou enveloppe ``items``)."""
        data = self._request("cards", cache_key="catalog:cards")
        if isinstance(data, dict) and isinstance(data.get("items"), list):
            return data["items"]
        if not isinstance(data, list):
            raise APIError("Format inattendu pour /cards (liste attendue).")
        return data

    def get_player(self, tag: str) -> dict[str, Any]:
        """Profil, collection et deck actuel d'un joueur."""
        normalized = self.normalize_tag(tag)
        data = self._request(
            f"players/{self._encode_tag(normalized)}",
            cache_key=f"player:{normalized}",
        )
        if not isinstance(data, dict):
            raise APIError("Format inattendu pour /players/{tag} (objet attendu).")
        return data

    def get_battlelog(self, tag: str) -> list[dict[str, Any]]:
        """25 derniers combats d'un joueur."""
        normalized = self.normalize_tag(tag)
        data = self._request(
            f"players/{self._encode_tag(normalized)}/battlelog",
            cache_key=f"battlelog:{normalized}",
        )
        if isinstance(data, dict) and isinstance(data.get("items"), list):
            return data["items"]
        if not isinstance(data, list):
            raise APIError("Format inattendu pour /battlelog (liste attendue).")
        return data

    def close(self) -> None:
        self.session.close()

    def __enter__(self) -> "ClashRoyaleClient":
        return self

    def __exit__(self, *args: object) -> None:
        self.close()
