from __future__ import annotations

from dataclasses import dataclass, field

import pytest

from app.services.custom_domain import lookup
from app.services.custom_domain.records import GITHUB_PAGES_A

URL = "/api/admin/v1/custom-domain"
RESOURCE = "admin.custom_domain"
PAGES_HOST = "studio.github.io"
MAIL = ["mailserver.purelymail.com"]


@dataclass
class FakeDns:
    """Public DNS for tests: records by (name, type), and which names are registered domains.

    A name and type not listed has no records; set one to None for DNS that does not answer.
    """
    answers: dict[tuple[str, str], list[str] | None] = field(default_factory=dict)
    apexes: set[str] = field(default_factory=set)

    def records(self, name: str, rdtype: str) -> list[str] | None:
        return self.answers.get((name, rdtype), [])

    def is_zone_apex(self, name: str) -> bool | None:
        return name in self.apexes

    def point_to_github(self, domain: str, pages_host: str = PAGES_HOST) -> None:
        """The records a correctly set up example.com has: GitHub's A records and a www CNAME."""
        self.apexes.add(domain)
        self.answers[(domain, "A")] = list(GITHUB_PAGES_A)
        self.answers[(f"www.{domain}", "CNAME")] = [pages_host]


def install_fake_dns(monkeypatch: pytest.MonkeyPatch) -> FakeDns:
    dns = FakeDns()
    monkeypatch.setattr(lookup, "records", dns.records)
    monkeypatch.setattr(lookup, "is_zone_apex", dns.is_zone_apex)
    return dns
