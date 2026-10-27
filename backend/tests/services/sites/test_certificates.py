from __future__ import annotations

import ssl
from contextlib import nullcontext

import pytest

from app.services.sites import certificates

ADDRESS = "joyce-robins.cms.fabermax.com"


class FakeTls:
    """The web server: no trusted certificate for the first `failures` attempts, then one."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch, failures: int) -> None:
        self.failures = failures
        self.attempts = 0
        monkeypatch.setattr(certificates, "_ready", set())
        monkeypatch.setattr(certificates.time, "sleep", lambda _seconds: None)
        monkeypatch.setattr(certificates.socket, "create_connection", self.connect)
        monkeypatch.setattr(certificates.ssl, "create_default_context", lambda: self)

    def connect(self, address: tuple[str, int], timeout: float) -> nullcontext:
        self.attempts += 1
        return nullcontext()

    def wrap_socket(self, _sock: object, server_hostname: str) -> nullcontext:
        if self.attempts <= self.failures:
            raise ssl.SSLCertVerificationError("certificate verify failed")
        return nullcontext()


def test_an_address_with_a_trusted_certificate_is_ready(monkeypatch: pytest.MonkeyPatch) -> None:
    tls = FakeTls(monkeypatch, failures=0)

    assert certificates.wait_for_certificate(ADDRESS) is True
    assert tls.attempts == 1


def test_it_waits_while_the_certificate_is_being_issued(monkeypatch: pytest.MonkeyPatch) -> None:
    tls = FakeTls(monkeypatch, failures=3)

    assert certificates.wait_for_certificate(ADDRESS) is True
    assert tls.attempts == 4


def test_a_ready_address_is_not_checked_again(monkeypatch: pytest.MonkeyPatch) -> None:
    tls = FakeTls(monkeypatch, failures=0)
    certificates.wait_for_certificate(ADDRESS)

    certificates.wait_for_certificate(ADDRESS)

    assert tls.attempts == 1


def test_it_gives_up_after_the_timeout(monkeypatch: pytest.MonkeyPatch) -> None:
    FakeTls(monkeypatch, failures=10**6)
    clock = iter(range(0, 10**6, 5))
    monkeypatch.setattr(certificates.time, "monotonic", lambda: next(clock))

    assert certificates.wait_for_certificate(ADDRESS, timeout=30) is False
