from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import requests

STATE_PATH = Path(__file__).with_name(".admin_auth_state.json")


def read_admin_auth_state() -> dict[str, Any]:
    if not STATE_PATH.exists():
        return {}
    return json.loads(STATE_PATH.read_text())


def write_admin_auth_state(state: dict[str, Any]) -> None:
    STATE_PATH.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n")


def clear_admin_auth_state() -> None:
    if STATE_PATH.exists():
        STATE_PATH.unlink()


def build_session_from_state(state: dict[str, Any]) -> requests.Session:
    cookie = state.get("session_cookie")
    assert isinstance(cookie, dict), "admin auth state missing session_cookie"
    assert isinstance(cookie.get("name"), str) and cookie["name"], "session_cookie.name missing"
    assert isinstance(cookie.get("value"), str) and cookie["value"], "session_cookie.value missing"

    session = requests.Session()
    session.cookies.set(cookie["name"], cookie["value"], path="/")
    return session
