from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from app.schemas.orion import OrionSiteProfileSummary
from app.services.orion.site_profile.cards import media, site_type, starter_pages


@dataclass(frozen=True)
class SiteProfileCardRegistryItem:
    card_key: str
    contract_for_model: Callable[[], dict[str, Any]]
    fallback_answer: Callable[..., tuple[str | None, str | None, str | None]]
    summarize: Callable[..., OrionSiteProfileSummary] | None = None


SITE_PROFILE_CARD_REGISTRY: tuple[SiteProfileCardRegistryItem, ...] = (
    SiteProfileCardRegistryItem(
        card_key=site_type.CARD_KEY,
        contract_for_model=site_type.card_contract_for_model,
        fallback_answer=site_type.fallback_decision_answer,
        summarize=site_type.summarize_site_type_card,
    ),
    SiteProfileCardRegistryItem(
        card_key=starter_pages.CARD_KEY,
        contract_for_model=starter_pages.card_contract_for_model,
        fallback_answer=starter_pages.fallback_decision_answer,
        summarize=starter_pages.summarize_starter_pages_card,
    ),
    SiteProfileCardRegistryItem(
        card_key=media.CARD_KEY,
        contract_for_model=media.card_contract_for_model,
        fallback_answer=media.fallback_decision_answer,
        summarize=media.summarize_media_card,
    ),
)


def _default_card_item() -> SiteProfileCardRegistryItem:
    return SITE_PROFILE_CARD_REGISTRY[0]


def get_site_profile_card_registry() -> tuple[SiteProfileCardRegistryItem, ...]:
    return SITE_PROFILE_CARD_REGISTRY


def get_site_profile_card_item(card_key: str | None) -> SiteProfileCardRegistryItem:
    for item in SITE_PROFILE_CARD_REGISTRY:
        if item.card_key == card_key:
            return item
    return _default_card_item()


def get_site_profile_card_contracts() -> list[dict[str, Any]]:
    return [item.contract_for_model() for item in SITE_PROFILE_CARD_REGISTRY]


def get_site_profile_card_contract(card_key: str | None) -> dict[str, Any]:
    return get_site_profile_card_item(card_key).contract_for_model()


def get_next_site_profile_card_key(card_key: str | None) -> str | None:
    for index, item in enumerate(SITE_PROFILE_CARD_REGISTRY):
        if item.card_key == card_key:
            next_index = index + 1
            if next_index < len(SITE_PROFILE_CARD_REGISTRY):
                return SITE_PROFILE_CARD_REGISTRY[next_index].card_key
            return None
    return _default_card_item().card_key


def get_site_profile_card_fallback_answer(
    card_key: str | None,
    message: str,
    *,
    mode: str,
    topic: str | None = None,
    target_card_key: str | None = None,
) -> tuple[str | None, str | None, str | None]:
    return get_site_profile_card_item(card_key).fallback_answer(
        message,
        mode=mode,
        topic=topic,
        target_card_key=target_card_key,
    )


def summarize_site_profile_card(
    card_key: str | None,
    *,
    admin_message: str,
    current_card_draft: dict[str, object] | None = None,
    context: object | None = None,
) -> OrionSiteProfileSummary:
    item = get_site_profile_card_item(card_key)
    if item.summarize is None:
        raise ValueError(f"Site Profile card does not have a summary engine yet: {item.card_key}")
    return item.summarize(
        admin_message=admin_message,
        current_card_draft=current_card_draft,
        context=context,
    )
