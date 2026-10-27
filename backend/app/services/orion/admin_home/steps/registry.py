from __future__ import annotations

from app.services.orion.admin_home.steps.export import export_step
from app.services.orion.admin_home.steps.footer import footer_step
from app.services.orion.admin_home.steps.header_nav import header_nav_step
from app.services.orion.admin_home.steps.media import media_step
from app.services.orion.admin_home.steps.pages import pages_step
from app.services.orion.admin_home.steps.site_config import site_config_step
from app.services.orion.admin_home.steps.site_profile import site_profile_step


def get_admin_home_steps() -> list[dict[str, object]]:
    return [
        site_profile_step(),
        site_config_step(),
        header_nav_step(),
        pages_step(),
        media_step(),
        footer_step(),
        export_step(),
    ]


def get_admin_home_step(step_key: str | None) -> dict[str, object] | None:
    if not step_key:
        return None

    aliases = {
        "header": "header_nav",
        "site_identity": "site_config",
    }
    normalized_key = aliases.get(step_key, step_key)

    for step in get_admin_home_steps():
        if step.get("page_key") == normalized_key or step.get("domain_key") == normalized_key:
            return step

    return None


def compact_admin_home_steps_for_model() -> list[dict[str, object]]:
    return [
        {
            "step": step.get("step", ""),
            "domain_key": step.get("domain_key", ""),
            "page_key": step.get("page_key", ""),
            "title": step.get("title", ""),
            "short_description": step.get("short_description", ""),
            "prompt_summary": step.get("prompt_summary", ""),
            "route": step.get("route", ""),
            "action_label": step.get("action_label", ""),
        }
        for step in get_admin_home_steps()
    ]
