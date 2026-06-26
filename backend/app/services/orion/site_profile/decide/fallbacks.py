from __future__ import annotations

from app.services.orion.site_profile.cards import get_site_profile_card_fallback_answer

from .contract import VALID_CARD_KEYS, safe_nullable_choice


def _compact_message(value: str) -> str:
    return " ".join(str(value or "").strip().lower().replace("-", " ").replace("_", " ").split())


def fallback_target_from_message(message: str) -> tuple[str | None, str | None]:
    compact = _compact_message(message)

    card_aliases = {
        "site type": "site_type",
        "site profile type": "site_type",
        "starter page": "site_type",
        "starter pages": "site_type",
        "template": "site_type",
        "templates": "site_type",
        "business type": "site_type",
        "audience": "site_type",
        "what i do": "site_type",
    }
    for phrase, target in card_aliases.items():
        if phrase in compact:
            return target, None

    domain_aliases = {
        "site name": "site_config",
        "logo": "site_config",
        "color": "site_config",
        "colors": "site_config",
        "font": "site_config",
        "theme": "site_config",
        "seo": "site_config",
        "search": "site_config",
        "header": "header_nav",
        "navigation": "header_nav",
        "nav": "header_nav",
        "menu": "header_nav",
        "page content": "pages",
        "edit page": "pages",
        "media role": "pages",
        "media roles": "pages",
        "image role": "pages",
        "image roles": "pages",
        "hero image": "pages",
        "project image": "pages",
        "service image": "pages",
        "inventory image": "pages",
        "collection": "media",
        "collections": "media",
        "media": "media",
        "image collection": "media",
        "image collections": "media",
        "images": "pages",
        "footer": "footer",
        "bottom": "footer",
    }
    for phrase, target in domain_aliases.items():
        if phrase in compact:
            return None, target

    return None, None


def fallback_answer(
    message: str,
    *,
    active_card_key: str,
    mode: str,
    topic: str | None,
    target_card_key: str | None,
    target_domain_key: str | None,
    answer: str | None,
) -> tuple[str | None, str | None, str | None, str | None]:
    resolved_topic, fallback_card, fallback_response = get_site_profile_card_fallback_answer(
        active_card_key,
        message,
        mode=mode,
        topic=topic,
        target_card_key=target_card_key,
    )
    guessed_card, guessed_domain = fallback_target_from_message(message)
    final_card = target_card_key or safe_nullable_choice(fallback_card, VALID_CARD_KEYS) or guessed_card
    final_domain = target_domain_key or guessed_domain
    final_answer = answer or fallback_response

    if final_domain and not final_answer:
        final_answer = (
            f"That belongs to {final_domain.replace('_', ' ').title()}, not Site Profile. "
            "Site Profile handles the site profile type and the initial starter page structure."
        )
    if final_card and not final_answer and final_card != active_card_key:
        final_answer = (
            f"That belongs to the {final_card.replace('_', ' ').title()} card. "
            "We can switch cards when you are ready."
        )

    return resolved_topic, final_card, final_domain, final_answer
