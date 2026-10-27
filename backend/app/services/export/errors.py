from __future__ import annotations

from app.services.errors import DomainError


def publish_target_missing() -> DomainError:
    return DomainError(
        code="ADMIN_EXPORT_TARGET_MISSING",
        message="This site has no publish target yet. Set its GitHub repository first.",
        status_code=409,
    )
