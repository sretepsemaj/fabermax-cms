import os

from fastapi import Header, HTTPException


def require_admin(x_admin_token: str | None = Header(default=None)):
    expected = os.getenv("ADMIN_TOKEN")
    if not expected:
        raise HTTPException(500, "ADMIN_TOKEN is not set")

    if not x_admin_token or x_admin_token != expected:
        raise HTTPException(401, "Unauthorized")
