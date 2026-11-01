"""Constrain requests, including redirects, to one public website."""
from __future__ import annotations

import ipaddress
import socket
import urllib.request
from urllib.parse import urldefrag, urljoin, urlsplit

from app.services.site_import.fetch import ImportFetchError


def site_origin(url: str) -> str:
    parsed = urlsplit(url)
    if parsed.scheme not in {"https", "http"} or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Use a public HTTP(S) website address without credentials")
    if parsed.port not in (None, 80, 443):
        raise ValueError("Only standard website ports are supported")
    return f"{parsed.scheme}://{parsed.netloc.lower()}"


def same_site_url(origin: str, value: str) -> str | None:
    try:
        url = urldefrag(urljoin(origin + "/", value.strip()))[0]
        parsed = urlsplit(url)
    except ValueError:
        return None
    if parsed.username or parsed.password or site_origin(origin) != f"{parsed.scheme}://{parsed.netloc.lower()}":
        return None
    return url


class OriginGuard(urllib.request.BaseHandler):
    """Every request/redirect must stay on the origin and resolve to public IPs.

    This is an operator CLI, not a remotely exposed URL-fetching endpoint.
    DNS is checked on every request; no custom proxy or authenticated fetch.
    """
    def __init__(self, origin: str) -> None:
        self.origin = site_origin(origin)

    def http_request(self, request: urllib.request.Request) -> urllib.request.Request:
        if same_site_url(self.origin, request.full_url) is None:
            raise ImportFetchError("An import request or redirect left the allowed website")
        host = urlsplit(request.full_url).hostname
        try:
            addresses = socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)
        except OSError as exc:
            raise ImportFetchError("Could not resolve the source website") from exc
        if not addresses or any(not ipaddress.ip_address(str(item[4][0])).is_global for item in addresses):
            raise ImportFetchError("Private, local and reserved network destinations are not allowed")
        return request

    https_request = http_request


def guarded_opener(origin: str) -> urllib.request.OpenerDirector:
    return urllib.request.build_opener(urllib.request.ProxyHandler({}), OriginGuard(origin))
