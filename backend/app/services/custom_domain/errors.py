from __future__ import annotations

from app.services.errors import DomainError


def custom_domain_missing() -> DomainError:
    return DomainError(
        code="ADMIN_CUSTOM_DOMAIN_MISSING",
        message="This site has no domain of its own yet. Add one first.",
        status_code=409,
    )


def custom_domain_taken(domain: str) -> DomainError:
    return DomainError(
        code="ADMIN_CUSTOM_DOMAIN_TAKEN",
        message=f"{domain} is already the domain of another site.",
        status_code=409,
    )
