from dataclasses import replace

import pytest

from src.api.cache import FileCache
from src.api.client import ClashRoyaleClient
from src.api.exceptions import (
    AuthenticationError,
    ForbiddenIPError,
    InvalidTagError,
    PlayerNotFoundError,
    RateLimitError,
)
from src.config import settings


class FakeResponse:
    def __init__(self, status_code=200, data=None, headers=None):
        self.status_code = status_code
        self._data = data if data is not None else []
        self.headers = headers or {}

    def json(self):
        return self._data


class FakeSession:
    def __init__(self, *responses):
        self.responses = list(responses)
        self.urls = []

    def get(self, url, **kwargs):
        self.urls.append(url)
        return self.responses.pop(0) if len(self.responses) > 1 else self.responses[0]

    def close(self):
        pass


def make_client(responses, cache=None, max_retries=0):
    config = replace(settings, api_token="test-token", cache_enabled=False, max_retries=max_retries)
    session = FakeSession(*responses)
    client = ClashRoyaleClient(
        config,
        cache=cache or FileCache(".", 0, enabled=False),
        session=session,
        sleeper=lambda _: None,
    )
    return client, session


def test_normalize_tag():
    client, _ = make_client([FakeResponse()])
    assert client.normalize_tag("qgrj0cy") == "#QGRJ0CY"
    assert client.normalize_tag("  #QGRJ0CY ") == "#QGRJ0CY"
    with pytest.raises(InvalidTagError):
        client.normalize_tag("bad tag!")


def test_error_mapping():
    for status, error in [
        (401, AuthenticationError),
        (403, ForbiddenIPError),
        (404, PlayerNotFoundError),
    ]:
        client, _ = make_client([FakeResponse(status)])
        with pytest.raises(error):
            client.get_player("#QGRJ0CY")


def test_rate_limit_error():
    client, _ = make_client([FakeResponse(429, headers={"Retry-After": "7"})])
    with pytest.raises(RateLimitError) as exc:
        client.get_player("#QGRJ0CY")
    assert exc.value.retry_after == 7.0


def test_retry_then_success():
    client, session = make_client([FakeResponse(500), FakeResponse(200, [{"id": 1}])], max_retries=2)
    assert client.get_cards() == [{"id": 1}]
    assert len(session.urls) == 2


def test_tag_is_url_encoded():
    client, session = make_client([FakeResponse(200, {})])
    client.get_player("#QGRJ0CY")
    assert "%23QGRJ0CY" in session.urls[0]


def test_cache_is_reused(tmp_path):
    cache = FileCache(tmp_path, ttl_seconds=60)
    client, session = make_client([FakeResponse(200, {"tag": "#QGRJ0CY"})], cache=cache)
    assert client.get_player("#QGRJ0CY")["tag"] == "#QGRJ0CY"

    cached_client, cached_session = make_client([], cache=cache)
    assert cached_client.get_player("#QGRJ0CY")["tag"] == "#QGRJ0CY"
    assert cached_session.urls == []
