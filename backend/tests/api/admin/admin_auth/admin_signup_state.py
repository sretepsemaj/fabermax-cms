from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import requests

STATE_PATH = Path(__file__).with_name(".admin_signup_state.json")


def get_signup_email() -> str:
    return os.getenv("SIGNUP_EMAIL", "signup@example.com").strip().lower()


def get_signup_password() -> str:
    return os.getenv("SIGNUP_PASSWORD", "test-signup-password1")


def get_signup_invite_token() -> str:
    return os.getenv("SIGNUP_INVITE_TOKEN", "test-signup-invite-token")


def read_admin_signup_state() -> dict[str, Any]:
    if not STATE_PATH.exists():
        return {}
    return json.loads(STATE_PATH.read_text())


def write_admin_signup_state(state: dict[str, Any]) -> None:
    STATE_PATH.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n")


def clear_admin_signup_state() -> None:
    if STATE_PATH.exists():
        STATE_PATH.unlink()


def build_session_from_signup_state(state: dict[str, Any]) -> requests.Session:
    cookie = state.get("session_cookie")
    assert isinstance(cookie, dict), "admin signup state missing session_cookie"
    assert isinstance(cookie.get("name"), str) and cookie["name"], "session_cookie.name missing"
    assert isinstance(cookie.get("value"), str) and cookie["value"], "session_cookie.value missing"

    session = requests.Session()
    session.cookies.set(cookie["name"], cookie["value"], path="/")
    return session
