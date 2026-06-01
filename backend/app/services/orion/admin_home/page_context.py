from __future__ import annotations

from app.services.orion.admin_home.steps import get_admin_home_steps
from app.services.orion.admin_home.topic_hints import admin_home_topic_hints_for_model


ADMIN_HOME_WELCOME_MESSAGE = (
    "Welcome! I’m Orion. I can help you set up this website step by step.\n\n"
    "This admin home page shows the main steps we’ll work through to get the site ready. "
    "I can answer questions about any step, or we can get started now."
)


def admin_home_page_context_for_model() -> dict[str, object]:
    return {
        "page_key": "admin_home",
        "purpose": "Explain the admin home setup map and help the admin choose where to start.",
        "welcome_message": ADMIN_HOME_WELCOME_MESSAGE,
        "allowed_modes": [
            "answer_question",
            "offer_route",
            "route",
            "unknown",
        ],
        "allowed_behavior": [
            "answer general questions about the setup steps",
            "explain which step a topic belongs to",
            "offer to start Step 01",
            "route to a setup step when requested",
        ],
        "not_allowed_behavior": [
            "collect setup values",
            "save changes",
            "patch settings",
            "create summaries or proposals",
            "pretend the admin is inside a later step",
        ],
        "steps": get_admin_home_steps(),
        "topic_hints": admin_home_topic_hints_for_model(),
    }
