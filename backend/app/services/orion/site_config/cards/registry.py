from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from app.schemas.orion import OrionSiteSummary
from app.services.orion.site_config.cards import (
    branding,
    components,
    seo,
    theme,
    typography,
)


@dataclass(frozen=True)
class SiteCardRegistryItem:
    card_key: str
    contract_for_model: Callable[[], dict[str, Any]]
    fallback_answer: Callable[..., tuple[str | None, str | None, str | None]]
    summarize: Callable[..., OrionSiteSummary]


SITE_CARD_REGISTRY: tuple[SiteCardRegistryItem, ...] = (
    SiteCardRegistryItem(
        card_key=branding.CARD_KEY,
        contract_for_model=branding.card_contract_for_model,
        fallback_answer=branding.fallback_decision_answer,
        summarize=branding.summarize_branding_card,
    ),
    SiteCardRegistryItem(
        card_key=typography.CARD_KEY,
        contract_for_model=typography.card_contract_for_model,
        fallback_answer=typography.fallback_decision_answer,
        summarize=typography.summarize_typography_card,
    ),
    SiteCardRegistryItem(
        card_key=theme.CARD_KEY,
        contract_for_model=theme.card_contract_for_model,
        fallback_answer=theme.fallback_decision_answer,
        summarize=theme.summarize_theme_card,
    ),
    SiteCardRegistryItem(
        card_key=components.CARD_KEY,
        contract_for_model=components.card_contract_for_model,
        fallback_answer=components.fallback_decision_answer,
        summarize=components.summarize_components_card,
    ),
    SiteCardRegistryItem(
        card_key=seo.CARD_KEY,
        contract_for_model=seo.card_contract_for_model,
        fallback_answer=seo.fallback_decision_answer,
        summarize=seo.summarize_seo_card,
    ),
)


def _default_card_item() -> SiteCardRegistryItem:
    return SITE_CARD_REGISTRY[0]



def get_site_card_registry() -> tuple[SiteCardRegistryItem, ...]:
    return SITE_CARD_REGISTRY



def get_site_card_item(card_key: str | None) -> SiteCardRegistryItem:
    for item in SITE_CARD_REGISTRY:
        if item.card_key == card_key:
            return item
    return _default_card_item()



def get_site_card_contracts() -> list[dict[str, Any]]:
    return [item.contract_for_model() for item in SITE_CARD_REGISTRY]



def get_site_card_contract(card_key: str | None) -> dict[str, Any]:
    return get_site_card_item(card_key).contract_for_model()



def get_next_site_card_key(card_key: str | None) -> str | None:
    for index, item in enumerate(SITE_CARD_REGISTRY):
        if item.card_key == card_key:
            next_index = index + 1
            if next_index < len(SITE_CARD_REGISTRY):
                return SITE_CARD_REGISTRY[next_index].card_key
            return None
    return _default_card_item().card_key



def get_site_card_fallback_answer(
    card_key: str | None,
    message: str,
    *,
    mode: str,
    topic: str | None = None,
    target_card_key: str | None = None,
) -> tuple[str | None, str | None, str | None]:
    return get_site_card_item(card_key).fallback_answer(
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
    context: Any = None,
    topic: str | None = None,
    proposal_task: str | None = None,
) -> OrionSiteSummary:
    return get_site_card_item(card_key).summarize(
        admin_message=admin_message,
        current_card_draft=current_card_draft,
        context=context,
        topic=topic,
        proposal_task=proposal_task,
    )
