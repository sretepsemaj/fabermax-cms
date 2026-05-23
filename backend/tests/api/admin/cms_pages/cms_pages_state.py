from __future__ import annotations

import json
from pathlib import Path
from typing import Any


STATE_PATH = Path(__file__).resolve().parent / ".cms_pages_state.json"


def read_cms_pages_state() -> dict[str, Any] | None:
    if not STATE_PATH.exists():
        return None

    return json.loads(STATE_PATH.read_text())


def write_cms_pages_state(state: dict[str, Any]) -> None:
    STATE_PATH.write_text(json.dumps(state, indent=2, sort_keys=True))


def clear_cms_pages_state() -> None:
    if STATE_PATH.exists():
        STATE_PATH.unlink()

