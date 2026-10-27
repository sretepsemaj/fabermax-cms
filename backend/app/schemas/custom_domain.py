from __future__ import annotations

import re
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.core.config import SITE_BASE_DOMAINS

# One DNS label: letters, digits and inner hyphens, at most 63 characters.
_LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")
# The last label is a real top-level domain: letters, or an internationalized xn-- name.
_TOP_LEVEL = re.compile(r"[a-z]{2,63}|xn--[a-z0-9-]{1,59}")
_SCHEMES = ("https://", "http://")
# Addresses that already belong to GitHub Pages or to the CMS itself.
_RESERVED = ("github.io", "localhost", *SITE_BASE_DOMAINS)

DnsRecordType = Literal["A", "AAAA", "CNAME"]


def _is_reserved(domain: str) -> bool:
    return any(domain == reserved or domain.endswith(f".{reserved}") for reserved in _RESERVED)


class CustomDomainUpdate(BaseModel):
    """Body for PUT /admin/v1/custom-domain: the domain the site's GitHub Pages answer at."""
    model_config = ConfigDict(extra="forbid")

    domain: str = Field(..., min_length=3, max_length=300)

    @field_validator("domain")
    @classmethod
    def normalize_domain(cls, value: str) -> str:
        """A bare hostname such as example.com or www.example.com, lowercased.

        A pasted address keeps only its hostname: https:// and a trailing slash
        are dropped, but a path, port or query is refused so nothing is guessed.
        """
        text = value.strip().lower()
        for scheme in _SCHEMES:
            if text.startswith(scheme):
                text = text[len(scheme):]
                break
        text = text.rstrip("/").rstrip(".")
        message = "domain must be a domain name such as example.com or www.example.com"
        try:
            # Turns a name like café.com into the xn-- form DNS and GitHub use.
            text = text.encode("idna").decode("ascii")
        except UnicodeError as exc:
            raise ValueError(message) from exc
        labels = text.split(".")
        if (len(text) > 253 or len(labels) < 2
                or not all(_LABEL.fullmatch(label) for label in labels)
                or not _TOP_LEVEL.fullmatch(labels[-1])):
            raise ValueError(message)
        if _is_reserved(text):
            raise ValueError("domain must be your own domain, not a github.io or FaberMax address")
        return text


class CustomDomain(BaseModel):
    """The site's own domain, and where its DNS should point."""
    domain: str | None = None
    # owner.github.io: the name a www or other subdomain record points to.
    github_pages_host: str | None = None
    # The domain's mail (MX) records as first seen; None until they could be read.
    mail_records: list[str] | None = None


class CustomDomainData(BaseModel):
    custom_domain: CustomDomain


class DnsRecordCheck(BaseModel):
    """One DNS record the domain needs, and what DNS answers today."""
    name: str
    type: DnsRecordType
    expected: list[str]
    found: list[str]
    required: bool
    ok: bool
    message: str


class MailCheck(BaseModel):
    """Whether the domain's email still goes where it went before the move.

    unchanged: same mail servers as first seen. changed: different ones, or
    none any more. none: the domain had no email to protect. unknown: DNS
    could not be read, so nothing is claimed.
    """
    status: Literal["unchanged", "changed", "none", "unknown"]
    before: list[str] | None
    now: list[str]
    message: str


class CustomDomainCheck(BaseModel):
    domain: str
    # Every required record is right; the next step is GitHub's "Enforce HTTPS".
    ready: bool
    records: list[DnsRecordCheck]
    mail: MailCheck
    message: str


class CustomDomainCheckData(BaseModel):
    result: CustomDomainCheck
