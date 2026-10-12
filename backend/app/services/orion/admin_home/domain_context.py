from __future__ import annotations

from app.services.orion.admin_home.context_select import select_admin_home_context
from app.services.orion.admin_home.steps import (
    compact_admin_home_steps_for_model,
    get_admin_home_steps,
)
from app.services.orion.site_context import cms_context_for_model

ADMIN_HOME_LOCATION: dict[str, object] = {
    "page_key": "admin_home",
    "title": "Admin Home",
    "purpose": "Setup map for the CMS.",
}

ADMIN_HOME_WELCOME_MESSAGE = (
    "Welcome! I’m Orion. I can help you set up this website step by step.\n\n"
    "This admin home page shows the main steps we’ll work through to get the site ready. "
    "I can answer questions about any step, or we can get started now."
)

ADMIN_HOME_ALLOWED_BEHAVIOR = [
    "answer general questions about the setup steps",
    "explain which step a topic belongs to",
    "offer to start Step 01",
    "route to a setup step when requested",
]

ADMIN_HOME_NOT_ALLOWED_BEHAVIOR = [
    "collect setup values",
    "save changes",
    "patch settings",
    "create summaries or proposals",
    "pretend the admin is inside a later step",
]


def admin_home_ui_context_for_model() -> dict[str, object]:
    return {
        **ADMIN_HOME_LOCATION,
        "welcome_message": ADMIN_HOME_WELCOME_MESSAGE,
        "allowed_modes": [
            "answer_question",
            "offer_navigation",
            "route",
            "unknown",
        ],
        "allowed_behavior": ADMIN_HOME_ALLOWED_BEHAVIOR,
        "not_allowed_behavior": ADMIN_HOME_NOT_ALLOWED_BEHAVIOR,
        "steps": get_admin_home_steps(),
    }


def admin_home_domain_context_for_model(admin_message: str) -> dict[str, object]:
    return {
        "current_location": ADMIN_HOME_LOCATION,
        "site_context": cms_context_for_model(),
        "selected_context": select_admin_home_context(admin_message),
        "available_steps": compact_admin_home_steps_for_model(),
        "allowed_behavior": ADMIN_HOME_ALLOWED_BEHAVIOR,
        "not_allowed_behavior": ADMIN_HOME_NOT_ALLOWED_BEHAVIOR,
    }
