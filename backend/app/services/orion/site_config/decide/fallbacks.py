from __future__ import annotations

from app.services.orion.site_config.cards import get_site_config_card_fallback_answer

from .contract import VALID_CARD_KEYS, VALID_DOMAIN_KEYS, safe_nullable_choice



def _compact_message(value: str) -> str:
    return " ".join(str(value or "").strip().lower().replace("-", " ").replace("_", " ").split())



def fallback_target_from_message(message: str) -> tuple[str | None, str | None]:
    compact = _compact_message(message)

    card_aliases = {
        "branding": "branding",
        "site name": "branding",
        "logo": "branding",
        "typography": "typography",
        "font": "typography",
        "fonts": "typography",
        "theme": "theme",
        "color": "theme",
        "colors": "theme",
        "components": "components",
        "button": "components",
        "radius": "components",
        "seo": "seo",
        "search": "seo",
        "search description": "seo",
    }
    for phrase, target in card_aliases.items():
        if phrase in compact:
            return target, None

    domain_aliases = {
        "starter page": "site_profile",
        "starter pages": "site_profile",
        "template": "site_profile",
        "templates": "site_profile",
        "media role": "site_profile",
        "media roles": "site_profile",
        "collection": "site_profile",
        "collections": "site_profile",
        "header": "header_nav",
        "navigation": "header_nav",
        "nav": "header_nav",
        "menu": "header_nav",
        "page content": "pages",
        "edit page": "pages",
        "footer": "footer",
        "bottom": "footer",
        "contact": "contact_page",
        "phone": "contact_page",
        "email": "contact_page",
        "address": "contact_page",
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
    resolved_topic, fallback_card, fallback_response = get_site_config_card_fallback_answer(
        active_card_key,
        message,
        mode=mode,
        topic=topic,
        target_card_key=target_card_key,
    )
    guessed_card, guessed_domain = fallback_target_from_message(message)
    final_card = target_card_key or safe_nullable_choice(fallback_card, VALID_CARD_KEYS) or guessed_card
    final_domain = target_domain_key or safe_nullable_choice(guessed_domain, VALID_DOMAIN_KEYS)
    final_answer = answer or fallback_response

    if final_domain and not final_answer:
        final_answer = (
            f"That belongs to {final_domain.replace('_', ' ').title()}, not Site Identity & Theme. "
            "This step handles branding, typography, colors, components, and SEO defaults."
        )
    if final_card and not final_answer and final_card != active_card_key:
        final_answer = (
            f"That belongs to the {final_card.replace('_', ' ').title()} card. "
            "We can switch cards when you are ready."
        )

    return resolved_topic, final_card, final_domain, final_answer
