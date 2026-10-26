from __future__ import annotations

from typing import Any

from app.schemas.orion import OrionSiteContext
from app.services.orion.admin_home.steps.site_config import site_config_step
from app.services.orion.site_config.summary_state import (
    compact_site_config_summary_context,
    current_site_config_summary_data,
)
from app.services.orion.site_context import cms_context_for_model

CARD_SUMMARY_SHAPES: dict[str, dict[str, str]] = {
    "branding": {
        "site_name": "string|null",
        "logo_path": "string|null",
        "site_name_font": "string|null",
    },
    "typography": {
        "primary_font": "string|null",
    },
    "theme": {
        "primary_color": "string|null",
        "accent_color": "string|null",
        "theme_mode": "light|dark|null",
    },
    "components": {
        "container_width": "string|null",
        "content_width": "string|null",
        "card_radius": "string|null",
        "button_radius": "string|null",
        "input_radius": "string|null",
    },
    "seo": {
        "seo_title": "string|null",
        "seo_description": "string|null",
    },
}

SITE_CONFIG_SUMMARY_SHAPE: dict[str, object] = {
    "card_key": "branding|typography|theme|components|seo",
    "card_summary": CARD_SUMMARY_SHAPES,
    "missing_fields": "active card field names only",
}

SITE_CONFIG_SAVE_SHAPE: dict[str, object] = {
    "identity": {
        "site_name": "string",
        "logo_media_key": "string|null",
        "logo_alt_text": "string|null",
    },
    "theme": {
        "fonts": {
            "primary": "string|null",
            "brand": "string|null",
            "nav": "string|null",
        },
        "colors": {
            "page": {
                "bg": "hex color",
                "panel": "hex color",
                "text": "hex color",
                "text_muted": "hex color",
                "border": "hex color",
            },
            "header": {
                "bg": "hex color",
                "text": "hex color",
                "border": "hex color",
            },
            "footer": {
                "bg": "hex color",
                "text": "hex color",
                "border": "hex color",
            },
            "button": {
                "bg": "hex color",
                "bg_hover": "hex color",
                "text": "hex color",
                "text_hover": "hex color",
            },
        },
        "layout": {
            "container_width": "CSS size|null",
            "content_width": "CSS size|null",
        },
        "radius": {
            "card": "CSS size|null",
            "button": "CSS size|null",
            "input": "CSS size|null",
        },
    },
    "seo_defaults": {
        "title": "string|null",
        "description": "string|null",
    },
}

CARD_SEQUENCE_REQUIRED_FIELDS: dict[str, list[str]] = {
    "branding": ["site_name"],
    "typography": [],
    "theme": [],
    "components": [],
    "seo": [],
}


def _controls_from_contract(contract: dict[str, Any]) -> list[str]:
    controls: list[str] = []
    for field in contract.get("allowed_fields", []):
        label = str(field or "").replace("_", " ").strip()
        if label:
            controls.append(label)
    return controls


def _cards_for_page_context() -> list[dict[str, object]]:
    from app.services.orion.site_config.cards import get_site_config_card_contracts

    cards: list[dict[str, object]] = []
    for index, contract in enumerate(get_site_config_card_contracts()):
        card_key = str(contract.get("card_key", ""))
        cards.append(
            {
                "card_key": card_key,
                "title": contract.get("title", ""),
                "order": index + 1,
                "purpose": contract.get("purpose", ""),
                "controls": _controls_from_contract(contract),
                "required_fields": CARD_SEQUENCE_REQUIRED_FIELDS.get(card_key, []),
            }
        )
    return cards


def _active_card_for_model(card_key: str | None) -> dict[str, Any]:
    from app.services.orion.site_config.cards import get_site_config_card_contract

    return get_site_config_card_contract(card_key or "branding")


def _field_catalog_for_page_context() -> dict[str, Any]:
    from app.services.orion.site_config.cards import get_site_config_card_contracts

    catalog: dict[str, Any] = {}
    for contract in get_site_config_card_contracts():
        card_key = str(contract.get("card_key", ""))
        field_help = contract.get("field_help")
        if not isinstance(field_help, dict):
            field_help = {}
        for field in contract.get("allowed_fields", []):
            field_key = str(field or "")
            if not field_key:
                continue
            catalog[field_key] = {
                "card_key": card_key,
                "label": field_key.replace("_", " ").title(),
                "description": str(field_help.get(field_key, "")),
            }
    return catalog


def _parent_step_context() -> dict[str, Any]:
    step = site_config_step()
    assistant_context = step.get("assistant_context")
    if not isinstance(assistant_context, dict):
        assistant_context = {}

    return {
        "step": step.get("step", ""),
        "domain_key": step.get("domain_key", "site_config"),
        "page_key": step.get("page_key", "site_config"),
        "title": step.get("title", "Site Identity & Theme"),
        "short_description": step.get("short_description", ""),
        "prompt_summary": step.get("prompt_summary", ""),
        "route": step.get("route", "/admin/site"),
        "action_label": step.get("action_label", "Edit Site Identity & Theme"),
        "assistant_context": {
            "purpose": assistant_context.get("purpose", step.get("short_description", "")),
            "owns": assistant_context.get("owns", []),
            "why_it_matters": assistant_context.get("why_it_matters", []),
            "what_admin_can_do": assistant_context.get("what_admin_can_do", []),
            "next_step_after_save": assistant_context.get("next_step_after_save", ""),
        },
    }


def site_config_page_context_for_model() -> dict[str, Any]:
    parent = _parent_step_context()
    assistant_context = parent["assistant_context"]
    assert isinstance(assistant_context, dict)

    return {
        "current_location": {
            "domain_key": parent["domain_key"],
            "page_key": parent["page_key"],
            "title": parent["title"],
            "route": parent["route"],
            "setup_step": f"step_{parent['step']}",
        },
        "site_context": cms_context_for_model(),
        "page_context": {
            "page_key": parent["page_key"],
            "step": parent["domain_key"],
            "title": parent["title"],
            "purpose": assistant_context.get("purpose") or parent["short_description"],
            "prompt_summary": parent["prompt_summary"],
            "owns": assistant_context.get("owns", []),
            "why_it_matters": assistant_context.get("why_it_matters", []),
            "what_admin_can_do": assistant_context.get("what_admin_can_do", []),
            "next_step_after_save": assistant_context.get("next_step_after_save", ""),
        },
        "available_cards": _cards_for_page_context(),
        "field_catalog": _field_catalog_for_page_context(),
        "rules": [
            "Use current_location to know where the admin is now.",
            "Use site_context to recognize when the admin asks about another CMS domain.",
            "Use page_context for Site Identity & Theme page-level answers.",
            "Use active_card for field changes. Only the active card may update data.",
            "Use card_key values only for cards on this page: branding, typography, theme, components, seo.",
            "Use target_card_key only when the target is another Site Identity & Theme card.",
            "Use target_domain_key when the target belongs to another CMS domain.",
        ],
    }


def site_config_decide_context_for_model(
    *,
    admin_message: str,
    card_key: str | None = None,
    current_draft: Any = None,
    current_card_draft: dict[str, object] | None = None,
    saved_card_values: dict[str, object] | None = None,
) -> dict[str, Any]:
    page_envelope = site_config_page_context_for_model()
    active_card = _active_card_for_model(card_key)

    draft_data: dict[str, object] | None = None
    if current_draft is not None:
        if hasattr(current_draft, "model_dump"):
            draft_data = current_site_config_summary_data(current_draft)
        elif isinstance(current_draft, dict):
            draft_data = compact_site_config_summary_context(current_draft)

    return {
        **page_envelope,
        "task": "site_config_card_decide",
        "active_card": active_card,
        "current_draft": draft_data,
        "current_card_draft": current_card_draft,
        "saved_card_values": saved_card_values,
        "admin_message": str(admin_message or "").strip(),
        "decision_shape": {
            "mode": "update_card|answer_question|save_card|switch_card|redirect_domain|off_topic",
            "card_key": "branding|typography|theme|components|seo|null",
            "target_card_key": "branding|typography|theme|components|seo|null",
            "target_domain_key": "site_profile|header_nav|pages|media|footer|contact_page|null",
            "offer_navigation": "boolean",
            "topic": "string|null",
            "answer": "string|null",
            "reason": "string|null",
            "should_change_draft": "boolean",
            "confidence": "low|medium|high",
        },
    }


def get_site_config_context() -> OrionSiteContext:
    parent = _parent_step_context()
    assistant_context = parent["assistant_context"]
    assert isinstance(assistant_context, dict)

    return OrionSiteContext(
        task="site_config_setup",
        goal=str(assistant_context.get("purpose") or parent["short_description"]),
        summary_shape=SITE_CONFIG_SUMMARY_SHAPE,
        proposal_shape=SITE_CONFIG_SAVE_SHAPE,
        field_catalog=_field_catalog_for_page_context(),
        required_summary_fields=[],
        model_instruction=(
            "Use site_config_page_context_for_model as the source of page context. "
            "Use the active_card contract as the source of truth for field changes. "
            "Keep JSON keys and card keys in English. "
            "Save fonts only under theme.fonts and colors only under the theme.colors page, header, footer and button groups; there are no flat color or font fields. "
            "Use the admin's language only for human-visible content such as site_name, seo_title, and seo_description. "
            "Put only active-card field names in missing_fields, and do not guess required fields unless the admin asks Orion to choose."
        ),
    )


# Compatibility alias during site_config normalization.
get_page_context = get_site_config_context
