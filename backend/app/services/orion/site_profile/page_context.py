from __future__ import annotations

from typing import Any

from app.schemas.orion import OrionSiteProfileContext
from app.services.orion.admin_home.steps.site_profile import site_profile_step
from app.services.orion.site_context import cms_context_for_model
from app.services.orion.site_profile.summary_state import compact_site_profile_summary_context


def _allowed_templates_from_parent(parent: dict[str, Any]) -> list[str]:
    assistant_context = parent.get("assistant_context")
    if not isinstance(assistant_context, dict):
        return ["home", "content", "images", "contact"]
    value = assistant_context.get("allowed_templates")
    return [str(item) for item in value] if isinstance(value, list) else ["home", "content", "images", "contact"]


def _allowed_media_roles_from_parent(parent: dict[str, Any]) -> list[str]:
    assistant_context = parent.get("assistant_context")
    if not isinstance(assistant_context, dict):
        return []
    value = assistant_context.get("allowed_media_roles")
    return [str(item) for item in value] if isinstance(value, list) else []


def _summary_shape_for_parent(parent: dict[str, Any]) -> dict[str, object]:
    templates = "|".join(_allowed_templates_from_parent(parent))
    return {
        "card_key": "site_type|starter_pages|media",
        "card_summary": {
            "site_type": {
                "site_type": "string|null",
                "business_type": "string|null",
                "primary_work": "string|null",
                "audience": "string|null",
            },
            "starter_pages": {
                "suggested_default_pages": ["string"],
                "suggested_templates": [templates],
            },
            "media": {
                "suggested_media_roles": _allowed_media_roles_from_parent(parent),
                "suggested_collections": ["string"],
            },
        },
        "missing_fields": "active card field names only",
    }


def _save_shape_for_parent(parent: dict[str, Any]) -> dict[str, object]:
    templates = "|".join(_allowed_templates_from_parent(parent))
    return {
        "profile_key": "string",
        "profile_version": "string",
        "label": "string",
        "description": "string",
        "status": "active|draft",
        "is_active": "boolean",
        "media_vocabulary": {
            "roles": _allowed_media_roles_from_parent(parent),
            "collections": ["string"],
        },
        "enabled_templates": [templates],
        "default_pages": [
            {"title": "string", "path": "string", "template": templates}
        ],
        "setup_questions": [
            {"key": "string", "question": "string", "examples": ["string"]}
        ],
        "agent_notes": "string",
        "metadata": {
            "site_type": "string",
            "business_type": "string",
            "primary_work": "string",
            "audience": "string",
        },
    }

CARD_SEQUENCE_REQUIRED_FIELDS: dict[str, list[str]] = {
    "site_type": ["primary_work"],
    "starter_pages": [],
    "media": [],
}


def _controls_from_contract(contract: dict[str, Any]) -> list[str]:
    controls: list[str] = []
    for field in contract.get("allowed_fields", []):
        label = str(field or "").replace("_", " ").strip()
        if label:
            controls.append(label)
    return controls


def _cards_for_page_context() -> list[dict[str, object]]:
    from app.services.orion.site_profile.cards import get_site_profile_card_contracts

    cards: list[dict[str, object]] = []
    for index, contract in enumerate(get_site_profile_card_contracts()):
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
    from app.services.orion.site_profile.cards import get_site_profile_card_contract

    return get_site_profile_card_contract(card_key or "site_type")


def _field_catalog_for_page_context() -> dict[str, Any]:
    from app.services.orion.site_profile.cards import get_site_profile_card_contracts

    catalog: dict[str, Any] = {}
    for contract in get_site_profile_card_contracts():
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
    step = site_profile_step()
    assistant_context = step.get("assistant_context")
    if not isinstance(assistant_context, dict):
        assistant_context = {}

    return {
        "step": step.get("step", ""),
        "domain_key": step.get("domain_key", "site_profile"),
        "page_key": step.get("page_key", "site_profile"),
        "title": step.get("title", "Site Profile"),
        "short_description": step.get("short_description", ""),
        "prompt_summary": step.get("prompt_summary", ""),
        "route": step.get("route", "/admin/site-profile"),
        "action_label": step.get("action_label", "Start Step 01"),
        "assistant_context": assistant_context,
    }


def site_profile_page_context_for_model() -> dict[str, Any]:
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
            "domain_key": parent["domain_key"],
            "page_key": parent["page_key"],
            "title": parent["title"],
            "purpose": assistant_context.get("purpose") or parent["short_description"],
            "prompt_summary": parent["prompt_summary"],
            "owns": assistant_context.get("owns", assistant_context.get("collects", [])),
            "collects": assistant_context.get("collects", assistant_context.get("owns", [])),
            "allowed_templates": assistant_context.get("allowed_templates", []),
            "allowed_media_roles": assistant_context.get("allowed_media_roles", []),
            "default_profile": assistant_context.get("default_profile", {}),
            "cards": assistant_context.get("cards", []),
            "why_it_matters": assistant_context.get("why_it_matters", []),
            "what_admin_can_do": assistant_context.get("what_admin_can_do", []),
            "next_step_after_save": assistant_context.get("next_step_after_save", ""),
        },
        "available_cards": _cards_for_page_context(),
        "field_catalog": _field_catalog_for_page_context(),
        "rules": [
            "Use current_location to know where the admin is now.",
            "Use site_context to recognize when the admin asks about another CMS domain.",
            "Use page_context for Site Profile page-level answers.",
            "Use active_card for field changes. Only the active card may update data.",
            "Use card_key values only for cards on this page: site_type, starter_pages, media.",
            "Use target_card_key only when the target is another Site Profile card.",
            "Use target_domain_key when the target belongs to another CMS domain.",
        ],
    }


def site_profile_decide_context_for_model(
    *,
    admin_message: str,
    card_key: str | None = None,
    current_draft: Any = None,
    current_card_draft: dict[str, object] | None = None,
) -> dict[str, Any]:
    page_envelope = site_profile_page_context_for_model()
    active_card = _active_card_for_model(card_key)

    draft_data: dict[str, object] | None = None
    if current_draft is not None:
        if hasattr(current_draft, "model_dump"):
            draft_data = compact_site_profile_summary_context(current_draft.model_dump())
        elif isinstance(current_draft, dict):
            draft_data = compact_site_profile_summary_context(current_draft)

    return {
        **page_envelope,
        "task": "site_profile_card_decide",
        "active_card": active_card,
        "current_draft": draft_data,
        "current_card_draft": current_card_draft,
        "admin_message": str(admin_message or "").strip(),
        "decision_shape": {
            "mode": "update_card|answer_question|save_card|switch_card|redirect_domain|off_topic",
            "card_key": "site_type|starter_pages|media|null",
            "target_card_key": "site_type|starter_pages|media|null",
            "target_domain_key": "site_config|header_nav|pages|media|footer|null",
            "offer_navigation": "boolean",
            "topic": "string|null",
            "answer": "string|null",
            "reason": "string|null",
            "should_change_draft": "boolean",
            "confidence": "low|medium|high",
        },
        "decision_rules": {
            "update_card": [
                "Use when the admin provides or changes values for active_card.allowed_fields.",
                "Set should_change_draft true.",
            ],
            "answer_question": [
                "Use when the admin asks what this page, active card, or active-card field means.",
                "Answer briefly and set should_change_draft false.",
            ],
            "save_card": [
                "Use when the admin clearly approves the active card draft or asks to save/continue.",
                "Set should_change_draft false.",
            ],
            "switch_card": [
                "Use when the admin asks to work on another Site Profile card.",
                "Set target_card_key and offer_navigation true.",
            ],
            "redirect_domain": [
                "Use when the admin asks about another CMS domain outside Site Profile.",
                "Set target_domain_key and keep target_card_key null.",
            ],
            "off_topic": [
                "Use when the admin asks for something outside the CMS setup assistant.",
                "Answer briefly and do not change draft data.",
            ],
        },
    }


def get_site_profile_context() -> OrionSiteProfileContext:
    parent = _parent_step_context()
    assistant_context = parent["assistant_context"]
    assert isinstance(assistant_context, dict)

    return OrionSiteProfileContext(
        task="site_profile_setup",
        goal=str(assistant_context.get("purpose") or parent["short_description"]),
        summary_shape=_summary_shape_for_parent(parent),
        proposal_shape=_save_shape_for_parent(parent),
        allowed_templates=_allowed_templates_from_parent(parent),
        allowed_media_roles=_allowed_media_roles_from_parent(parent),
        required_summary_fields=["primary_work"],
        deferred_to_site_config=["site_name", "logo", "colors", "fonts", "seo"],
        model_instruction=(
            "Use site_profile_page_context_for_model as the source of page context. "
            "Use the active_card contract as the source of truth for field changes. "
            "Keep JSON keys, card keys, template values, media role values, and collection values in English. "
            "Use only allowed template values and allowed media role values. Put only active-card field names in missing_fields."
        ),
    )
