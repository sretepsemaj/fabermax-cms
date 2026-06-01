from __future__ import annotations

from app.services.orion.admin_home.steps.assets import assets_step
from app.services.orion.admin_home.steps.footer import footer_step
from app.services.orion.admin_home.steps.header import header_step
from app.services.orion.admin_home.steps.pages import pages_step
from app.services.orion.admin_home.steps.site_identity import site_identity_step
from app.services.orion.admin_home.steps.site_profile import site_profile_step


def get_admin_home_steps() -> list[dict[str, object]]:
    return [
        site_profile_step(),
        site_identity_step(),
        header_step(),
        pages_step(),
        assets_step(),
        footer_step(),
    ]


def get_admin_home_step(card_key: str | None) -> dict[str, object] | None:
    if not card_key:
        return None

    for step in get_admin_home_steps():
        if step.get("card_key") == card_key:
            return step

    return None


def compact_admin_home_steps_for_model() -> list[dict[str, object]]:
    return [
        {
            "step": step.get("step", ""),
            "card_key": step.get("card_key", ""),
            "title": step.get("title", ""),
            "short_description": step.get("short_description", ""),
            "route": step.get("route", ""),
            "action_label": step.get("action_label", ""),
        }
        for step in get_admin_home_steps()
    ]
