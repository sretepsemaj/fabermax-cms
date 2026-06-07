from __future__ import annotations

import json
from pathlib import Path
from typing import Any


STATE_PATH = Path(__file__).resolve().parent / ".orion_site_profile_state.json"

SITE_TYPE_MESSAGE = "this is a services site for an electrician serving potential customers"
STARTER_PAGES_MESSAGE = "home about services projects contact"
MEDIA_MESSAGE = "hero image profile image service image and project image, collections projects and services"



def read_orion_site_profile_state() -> dict[str, Any] | None:
    if not STATE_PATH.exists():
        return None
    return json.loads(STATE_PATH.read_text())



def write_orion_site_profile_state(state: dict[str, Any]) -> None:
    STATE_PATH.write_text(json.dumps(state, indent=2, sort_keys=True))



def clear_orion_site_profile_state() -> None:
    if STATE_PATH.exists():
        STATE_PATH.unlink()
