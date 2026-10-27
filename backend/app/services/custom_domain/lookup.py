"""Reading a domain's public DNS records from the server, as plain strings."""
from __future__ import annotations

import dns.exception
import dns.name
import dns.resolver

# One slow or broken name server should not hold the admin page for long.
_LIFETIME_SECONDS = 5.0


def _resolver() -> dns.resolver.Resolver:
    resolver = dns.resolver.Resolver()
    resolver.lifetime = _LIFETIME_SECONDS
    # Every check asks DNS again, so a record the customer just fixed shows up.
    resolver.cache = None
    return resolver


def records(name: str, rdtype: str) -> list[str] | None:
    """The name's records of one type, sorted; [] when it has none, None when DNS could not be read.

    Names come back lowercased without the trailing dot. Mail records keep only
    the mail server's name, since a changed priority does not move email.
    """
    try:
        answer = _resolver().resolve(name, rdtype)
    except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer):
        return []
    except dns.exception.DNSException:
        return None
    values = []
    for record in answer:
        target = getattr(record, "exchange", None) or getattr(record, "target", None)
        value = target.to_text() if target is not None else record.to_text()
        values.append(value.lower().rstrip("."))
    return sorted(set(values))


def is_zone_apex(name: str) -> bool | None:
    """Whether the name is a registered domain itself (example.com, not www.example.com).

    None when DNS could not tell, for example for a domain not registered yet.
    """
    try:
        zone = dns.resolver.zone_for_name(name, resolver=_resolver())
    except dns.exception.DNSException:
        return None
    return zone == dns.name.from_text(name)
