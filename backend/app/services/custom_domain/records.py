"""The DNS records GitHub Pages needs for a domain, checked against what DNS answers."""
from __future__ import annotations

from typing import Literal

from app.schemas.custom_domain import DnsRecordCheck, DnsRecordType
from app.services.custom_domain import lookup

# GitHub Pages' addresses for a domain's own (apex) records, from GitHub's docs.
GITHUB_PAGES_A = ["185.199.108.153", "185.199.109.153", "185.199.110.153", "185.199.111.153"]
GITHUB_PAGES_AAAA = ["2606:50c0:8000::153", "2606:50c0:8001::153", "2606:50c0:8002::153", "2606:50c0:8003::153"]


def check_records(domain: str, pages_host: str) -> list[DnsRecordCheck]:
    """Each record the domain needs, first the one GitHub serves the site on.

    example.com needs GitHub's A records, and www.example.com a CNAME so the
    www address works too. www.example.com needs the CNAME, and the bare
    domain's A records so it forwards to www. Any other subdomain, such as
    blog.example.com, needs only its CNAME.
    """
    if domain.startswith("www."):
        return [_cname(domain, pages_host, required=True), *_apex(domain.removeprefix("www."), required=False)]
    if _is_apex(domain):
        return [*_apex(domain, required=True), _cname(f"www.{domain}", pages_host, required=False)]
    return [_cname(domain, pages_host, required=True)]


def _is_apex(domain: str) -> bool:
    apex = lookup.is_zone_apex(domain)
    # A domain DNS cannot place, often one not registered yet, counts as a
    # bare domain when it has two parts, like example.com.
    return apex is True or (not apex and domain.count(".") == 1)


def _apex(domain: str, *, required: bool) -> list[DnsRecordCheck]:
    a = _addresses(domain, "A", GITHUB_PAGES_A, required=required)
    aaaa = _addresses(domain, "AAAA", GITHUB_PAGES_AAAA, required=False)
    # IPv6 records are optional, but one left pointing at the old host sends
    # some visitors there, so it is only listed when it exists.
    return [a, aaaa] if aaaa.found else [a]


def _addresses(name: str, rdtype: Literal["A", "AAAA"], expected: list[str], *, required: bool) -> DnsRecordCheck:
    found = lookup.records(name, rdtype)
    if found is None:
        return _unreadable(name, rdtype, expected, required)
    stray = [value for value in found if value not in expected]
    if stray and len(stray) == len(found):
        message = f"Replace the {rdtype} record(s) for {name} ({', '.join(stray)}) with GitHub's {len(expected)} addresses."
    elif stray:
        message = f"Remove the {rdtype} record(s) for {name} that point elsewhere: {', '.join(stray)}."
    elif not found:
        message = f"Add {len(expected)} {rdtype} records for {name}, one for each address."
    elif len(found) < len(expected):
        message = f"Works. Add the other {rdtype} records for {name} too, so the site stays up if one GitHub address fails."
    else:
        message = f"{name} points to GitHub Pages."
    ok = bool(found) and not stray
    return DnsRecordCheck(name=name, type=rdtype, expected=expected, found=found, required=required, ok=ok, message=message)


def _cname(name: str, pages_host: str, *, required: bool) -> DnsRecordCheck:
    found = lookup.records(name, "CNAME")
    if found is None:
        return _unreadable(name, "CNAME", [pages_host], required)
    if found == [pages_host]:
        message = f"{name} points to {pages_host}."
    elif found:
        message = f"Change the CNAME record for {name} from {found[0]} to {pages_host}."
    else:
        message = f"Add a CNAME record for {name} pointing to {pages_host}."
    return DnsRecordCheck(
        name=name, type="CNAME", expected=[pages_host], found=found, required=required, ok=found == [pages_host], message=message
    )


def _unreadable(name: str, rdtype: DnsRecordType, expected: list[str], required: bool) -> DnsRecordCheck:
    return DnsRecordCheck(
        name=name,
        type=rdtype,
        expected=expected,
        found=[],
        required=required,
        ok=False,
        message=f"DNS did not answer for {name}. Try the check again in a minute.",
    )
