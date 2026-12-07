"""Shared fixtures for the SmartHub integration tests."""

from __future__ import annotations

import json
import ssl
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import aiohttp
import pytest

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture(autouse=True)
def auto_recorder(recorder_mock):
    """Every test gets a recorder: the integration depends on it for statistics."""
    yield


@pytest.fixture
def poll_complete() -> dict[str, Any]:
    return json.loads((FIXTURES / "poll_complete.json").read_text())


class FakeCookie:
    def __init__(self, key: str, value: str) -> None:
        self.key = key
        self.value = value


class FakeResponse:
    def __init__(self, status: int = 200, body: Any = None) -> None:
        self.status = status
        self._body = body

    async def json(self, content_type=None):
        if isinstance(self._body, Exception):
            raise self._body
        return self._body

    async def read(self):
        return b""

    async def __aenter__(self):
        return self

    async def __aexit__(self, *args):
        return False


class FakeSession:
    """Scripted aiohttp session: each call pops the next response for its path."""

    def __init__(self, routes: dict[str, list[Any]]) -> None:
        self.routes = routes
        self.cookie_jar = [FakeCookie("XSRF-TOKEN", "xsrf-value")]
        self.calls: list[tuple[str, str, dict]] = []

    def _next(self, method: str, url: str, **kwargs):
        path = url.split(".coop", 1)[1]
        self.calls.append((method, path, kwargs))
        item = self.routes[path].pop(0)
        # aiohttp's certificate error is also a ValueError, so any exception
        # raises here; a body that fails to parse goes in FakeResponse instead.
        if isinstance(item, Exception):
            raise item
        return item

    def get(self, url, **kwargs):
        return self._next("GET", url, **kwargs)

    def post(self, url, **kwargs):
        return self._next("POST", url, **kwargs)

    def request(self, method, url, **kwargs):
        return self._next(method, url, **kwargs)


LOGIN_OK = {
    "status": "SUCCESS",
    "authorizationToken": "tok",
    "expiration": 4102444800000,
}


def _connection_key() -> Any:
    """Stand in for aiohttp's ConnectionKey, with the fields its errors print."""
    return SimpleNamespace(
        host="example.smarthub.coop", port=443, ssl=True, is_ssl=True
    )


def dns_error() -> aiohttp.ClientConnectorDNSError:
    """What aiohttp raises when the portal's host name does not resolve."""
    return aiohttp.ClientConnectorDNSError(
        _connection_key(), OSError(-2, "Name or service not known")
    )


def certificate_error() -> aiohttp.ClientConnectorCertificateError:
    """What aiohttp raises when the portal's certificate fails verification."""
    return aiohttp.ClientConnectorCertificateError(
        _connection_key(),
        ssl.SSLCertVerificationError(
            1, "[SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed"
        ),
    )
