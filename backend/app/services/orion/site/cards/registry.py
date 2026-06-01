from __future__ import annotations

from typing import Any

from app.services.orion.site.cards import branding, theme, typography


def get_site_card_contract(card_key: str | None) -> dict[str, Any]:
    if card_key == branding.CARD_KEY:
        return branding.card_contract_for_model()
    if card_key == typography.CARD_KEY:
        return typography.card_contract_for_model()
    if card_key == theme.CARD_KEY:
        return theme.card_contract_for_model()

    return branding.card_contract_for_model()


def get_site_card_fallback_answer(
    card_key: str | None,
    message: str,
    *,
    mode: str,
    topic: str | None = None,
    target_card_key: str | None = None,
) -> tuple[str | None, str | None, str | None]:
    if card_key == branding.CARD_KEY:
        return branding.fallback_decision_answer(
            message,
            mode=mode,
            topic=topic,
            target_card_key=target_card_key,
        )
    if card_key == typography.CARD_KEY:
        return typography.fallback_decision_answer(
            message,
            mode=mode,
            topic=topic,
            target_card_key=target_card_key,
        )
    if card_key == theme.CARD_KEY:
        return theme.fallback_decision_answer(
            message,
            mode=mode,
            topic=topic,
            target_card_key=target_card_key,
        )

    return branding.fallback_decision_answer(
        message,
        mode=mode,
        topic=topic,
        target_card_key=target_card_key,
    )


def summarize_site_card(
    card_key: str | None,
    *,
    admin_message: str,
    current_card_draft: dict[str, object] | None = None,
    capabilities: Any = None,
) -> Any:
    if card_key == branding.CARD_KEY:
        return branding.summarize_branding_card(
            admin_message=admin_message,
            current_card_draft=current_card_draft,
            capabilities=capabilities,
        )
    if card_key == typography.CARD_KEY:
        return typography.summarize_typography_card(
            admin_message=admin_message,
            current_card_draft=current_card_draft,
            capabilities=capabilities,
        )
    if card_key == theme.CARD_KEY:
        return theme.summarize_theme_card(
            admin_message=admin_message,
            current_card_draft=current_card_draft,
            capabilities=capabilities,
        )

    return branding.summarize_branding_card(
        admin_message=admin_message,
        current_card_draft=current_card_draft,
        capabilities=capabilities,
    )
