"""Couche d'accès à l'API Clash Royale."""

from .cache import FileCache
from .client import ClashRoyaleClient
from .exceptions import (
    APIError,
    AuthenticationError,
    ClashRoyaleError,
    ConfigurationError,
    ForbiddenIPError,
    InvalidTagError,
    NetworkError,
    PlayerNotFoundError,
    RateLimitError,
)

__all__ = [
    "APIError",
    "AuthenticationError",
    "ClashRoyaleClient",
    "ClashRoyaleError",
    "ConfigurationError",
    "FileCache",
    "ForbiddenIPError",
    "InvalidTagError",
    "NetworkError",
    "PlayerNotFoundError",
    "RateLimitError",
]
