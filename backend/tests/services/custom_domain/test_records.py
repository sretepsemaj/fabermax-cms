from __future__ import annotations

import pytest

from app.services.custom_domain.records import (
    GITHUB_PAGES_A,
    GITHUB_PAGES_AAAA,
    check_records,
)
from tests.support.helpers.custom_domain import PAGES_HOST, FakeDns, install_fake_dns

SQUARESPACE_A = "198.185.159.144"


@pytest.fixture
def dns(monkeypatch: pytest.MonkeyPatch) -> FakeDns:
    return install_fake_dns(monkeypatch)


def _summary(domain: str) -> list[tuple[str, str, bool, bool]]:
    return [(r.name, r.type, r.required, r.ok) for r in check_records(domain, PAGES_HOST)]


def test_a_bare_domain_needs_githubs_a_records_and_suggests_www(dns: FakeDns) -> None:
    dns.point_to_github("example.com")

    assert _summary("example.com") == [("example.com", "A", True, True), ("www.example.com", "CNAME", False, True)]


def test_a_www_domain_needs_its_cname_and_suggests_the_bare_domain(dns: FakeDns) -> None:
    dns.point_to_github("example.com")

    assert _summary("www.example.com") == [("www.example.com", "CNAME", True, True), ("example.com", "A", False, True)]


def test_another_subdomain_needs_only_its_cname(dns: FakeDns) -> None:
    dns.apexes.add("example.com")
    dns.answers[("blog.example.com", "CNAME")] = [PAGES_HOST]

    assert _summary("blog.example.com") == [("blog.example.com", "CNAME", True, True)]


def test_an_unregistered_two_part_domain_counts_as_bare(dns: FakeDns) -> None:
    assert [r.type for r in check_records("not-yet-bought.com", PAGES_HOST)] == ["A", "CNAME"]


def test_an_a_record_left_at_the_old_host_must_go(dns: FakeDns) -> None:
    dns.point_to_github("example.com")
    dns.answers[("example.com", "A")] = [*GITHUB_PAGES_A, SQUARESPACE_A]

    record = check_records("example.com", PAGES_HOST)[0]

    assert record.ok is False
    assert SQUARESPACE_A in record.message


def test_one_github_a_record_works_but_asks_for_the_rest(dns: FakeDns) -> None:
    dns.point_to_github("example.com")
    dns.answers[("example.com", "A")] = GITHUB_PAGES_A[:1]

    record = check_records("example.com", PAGES_HOST)[0]

    assert record.ok is True
    assert "Add the other" in record.message


def test_ipv6_records_show_only_when_the_domain_has_some(dns: FakeDns) -> None:
    dns.point_to_github("example.com")
    dns.answers[("example.com", "AAAA")] = ["2001:db8::1"]

    aaaa = [r for r in check_records("example.com", PAGES_HOST) if r.type == "AAAA"]

    assert [(r.required, r.ok) for r in aaaa] == [(False, False)]


def test_githubs_ipv6_records_are_right(dns: FakeDns) -> None:
    dns.point_to_github("example.com")
    dns.answers[("example.com", "AAAA")] = list(GITHUB_PAGES_AAAA)

    assert all(r.ok for r in check_records("example.com", PAGES_HOST))


def test_a_cname_pointing_elsewhere_names_both_hosts(dns: FakeDns) -> None:
    dns.apexes.add("example.com")
    dns.answers[("www.example.com", "CNAME")] = ["ext-cust.squarespace.com"]

    record = check_records("www.example.com", PAGES_HOST)[0]

    assert record.ok is False
    assert "ext-cust.squarespace.com" in record.message and PAGES_HOST in record.message


def test_dns_that_does_not_answer_is_not_ok(dns: FakeDns) -> None:
    dns.apexes.add("example.com")
    dns.answers[("example.com", "A")] = None

    record = check_records("example.com", PAGES_HOST)[0]

    assert (record.ok, record.found) == (False, [])
    assert "did not answer" in record.message
