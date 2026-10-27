"""A site's own address has its HTTPS certificate before anyone is sent there.

The web server in front of the app requests a certificate for an address the
first time it is opened (ops/Caddyfile, on-demand TLS). Until it arrives, a
browser shows a "connection is not private" warning, which is what a new
customer met right after signing up. Opening the address from here first
lets the browser arrive once the certificate is ready.
"""
from __future__ import annotations

import logging
import socket
import ssl
import time

logger = logging.getLogger(__name__)

# Issuing a certificate usually takes a few seconds; past this, send the user
# on anyway rather than leave them on a hanging sign-in.
WAIT_SECONDS = 30.0
_RETRY_SECONDS = 1.0

# Addresses already seen with a valid certificate, so later sign-ins skip the check.
_ready: set[str] = set()


def wait_for_certificate(address: str, *, timeout: float = WAIT_SECONDS) -> bool:
    """Whether the address answers HTTPS with a certificate browsers trust, waiting up to `timeout`."""
    host, _, port = address.partition(":")
    if address in _ready:
        return True
    context = ssl.create_default_context()
    deadline = time.monotonic() + timeout
    while True:
        remaining = deadline - time.monotonic()
        try:
            with (
                socket.create_connection((host, int(port or 443)), timeout=max(remaining, 1.0)) as sock,
                context.wrap_socket(sock, server_hostname=host),
            ):
                _ready.add(address)
                return True
        except OSError:
            # ssl.SSLError is an OSError too: no certificate yet, or not a trusted one.
            if time.monotonic() + _RETRY_SECONDS >= deadline:
                logger.warning("No trusted HTTPS certificate for %s after %.0f seconds", address, timeout)
                return False
            time.sleep(_RETRY_SECONDS)
