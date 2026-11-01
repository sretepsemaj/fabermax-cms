import socket
from urllib.request import Request

import pytest

from app.services.site_import.fetch import ImportFetchError
from app.services.site_import.web.urls import OriginGuard, same_site_url, site_origin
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
