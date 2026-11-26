"""Erreurs métier de la couche API."""


class ClashRoyaleError(Exception):
    """Exception de base pour toutes les erreurs du projet."""


class ConfigurationError(ClashRoyaleError):
    """Token absent ou configuration invalide."""


class InvalidTagError(ClashRoyaleError):
    """Le tag joueur fourni est mal formé."""


class AuthenticationError(ClashRoyaleError):
    """Token invalide (HTTP 401)."""


class ForbiddenIPError(ClashRoyaleError):
    """IP non autorisée sur le portail développeur (HTTP 403)."""


class PlayerNotFoundError(ClashRoyaleError):
    """Joueur introuvable (HTTP 404)."""


class RateLimitError(ClashRoyaleError):
    """Limite de requêtes atteinte (HTTP 429)."""

    def __init__(self, message: str, retry_after: float | None = None) -> None:
        super().__init__(message)
        self.retry_after = retry_after


class NetworkError(ClashRoyaleError):
    """Problème réseau / timeout."""


class APIError(ClashRoyaleError):
    """Erreur HTTP générique ou réponse inattendue."""

    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code
