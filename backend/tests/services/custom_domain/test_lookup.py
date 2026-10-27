from __future__ import annotations

import dns.exception
import dns.resolver
import pytest

from app.services.custom_domain import lookup


def _resolver_raising(monkeypatch: pytest.MonkeyPatch, error: Exception) -> None:
    def resolve(self: dns.resolver.Resolver, *args: object, **kwargs: object) -> None:
        raise error

    monkeypatch.setattr(dns.resolver.Resolver, "resolve", resolve)


@pytest.mark.parametrize("error", [dns.resolver.NXDOMAIN(), dns.resolver.NoAnswer()])
def test_a_name_without_records_has_none(monkeypatch: pytest.MonkeyPatch, error: Exception) -> None:
    _resolver_raising(monkeypatch, error)

    assert lookup.records("example.com", "A") == []


def test_dns_that_times_out_is_unknown(monkeypatch: pytest.MonkeyPatch) -> None:
    _resolver_raising(monkeypatch, dns.exception.Timeout())

    assert lookup.records("example.com", "A") is None
