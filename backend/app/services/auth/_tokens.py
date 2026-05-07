from __future__ import annotations

import hashlib
import secrets

from app.services.auth._config import admin_session_token_pepper


def generate_session_token() -> str:
    return secrets.token_urlsafe(48)


def hash_session_token(raw_token: str) -> str:
    token_bytes = raw_token.encode("utf-8")
    digest = hashlib.sha256(admin_session_token_pepper() + token_bytes).hexdigest()
    return digest

