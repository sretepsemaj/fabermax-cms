import socket
from urllib.request import Request

import pytest

from app.services.site_import.fetch import ImportFetchError
from app.services.site_import.web.urls import (
    OriginGuard,
    PublicGuard,
    same_site_url,
    site_origin,
)
from tests.support.payloads.web_import import ORIGIN


def test_only_same_origin_references_are_resolved() -> None:
    assert same_site_url(ORIGIN, "/work/#detail") == ORIGIN + "/work/"
    assert same_site_url(ORIGIN, "https://other.example/work") is None
    assert same_site_url(ORIGIN, "//other.example/work") is None
    assert same_site_url(ORIGIN, "javascript:alert(1)") is None


@pytest.mark.parametrize("url", ["file:///etc/passwd", "https://user:secret@example.com", "http://example.com:4000"])
def test_source_address_rejects_non_web_credentials_and_custom_ports(url: str) -> None:
    with pytest.raises(ValueError):
        site_origin(url)


def test_request_guard_rejects_redirect_to_another_origin() -> None:
    with pytest.raises(ImportFetchError, match="left the allowed"):
        OriginGuard(ORIGIN).https_request(Request("https://other.example/"))


@pytest.mark.parametrize("address", ["127.0.0.1", "10.0.0.1", "169.254.169.254", "::1"])
def test_request_guard_rejects_nonpublic_resolution(monkeypatch: pytest.MonkeyPatch, address: str) -> None:
    monkeypatch.setattr(socket, "getaddrinfo", lambda *a, **k: [(socket.AF_INET, socket.SOCK_STREAM, 6, "", (address, 443))])
    with pytest.raises(ImportFetchError, match="Private, local"):
        OriginGuard(ORIGIN).http_request(Request(ORIGIN + "/"))


@pytest.mark.parametrize("address", ["127.0.0.1", "10.0.0.1", "169.254.169.254", "::1"])
def test_public_guard_rejects_nonpublic_resolution_on_any_host(monkeypatch: pytest.MonkeyPatch, address: str) -> None:
    monkeypatch.setattr(socket, "getaddrinfo", lambda *a, **k: [(socket.AF_INET, socket.SOCK_STREAM, 6, "", (address, 443))])
    with pytest.raises(ImportFetchError, match="Private, local"):
        PublicGuard().https_request(Request("https://cdn.example/site.css"))


def test_public_guard_allows_a_public_cdn(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(socket, "getaddrinfo", lambda *a, **k: [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.215.14", 443))])
    request = Request("https://cdn.example/site.css")
    assert PublicGuard().https_request(request) is request


@pytest.mark.parametrize("url", ["https://user:secret@cdn.example/a.css", "http://cdn.example:4000/a.css"])
def test_public_guard_rejects_credentials_and_custom_ports(url: str) -> None:
    with pytest.raises(ImportFetchError, match="standard ports"):
        PublicGuard().http_request(Request(url))
