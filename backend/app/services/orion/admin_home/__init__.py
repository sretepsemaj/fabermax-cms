from __future__ import annotations

from app.services.orion.admin_home.decide import decide_admin_home_route
from app.services.orion.admin_home.page_context import (
    ADMIN_HOME_WELCOME_MESSAGE,
    admin_home_page_context_for_model,
)

__all__ = [
    "ADMIN_HOME_WELCOME_MESSAGE",
    "admin_home_page_context_for_model",
    "decide_admin_home_route",
]
