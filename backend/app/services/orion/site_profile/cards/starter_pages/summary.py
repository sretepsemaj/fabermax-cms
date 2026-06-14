from __future__ import annotations

from typing import Any

from app.schemas.orion import OrionSiteProfileContext, OrionSiteProfileSummary
from app.services.orion.model import run_orion_json_model
from app.services.orion.text import string_list
from app.services.orion.site_profile.cards.starter_pages.contract import (
    card_contract_for_model,
    empty_card_summary,
)
from app.services.orion.site_profile.page_context import site_profile_page_context_for_model


STARTER_PAGES_SUMMARY_SYSTEM_PROMPT = (
    "You are an Orion card summary assistant for Step 01 Starter Pages. "
    "Your job is to extract only the fields allowed by the active card. "
    "Do not answer questions. Do not save data. Do not include site type, business type, audience, media organization, branding, visual style, SEO, header, or footer fields. "
    "Return JSON only. Keep JSON keys and template values in English."
)

STARTER_PAGES_SUMMARY_SCHEMA: dict[str, Any] = {
    "type": "object",
    "additionalProperties": False,
    "required": [
        "suggested_default_pages",
        "suggested_templates",
        "missing_fields",
    ],
    "properties": {
        "suggested_default_pages": {
            "type": "array",
            "items": {"type": "string"},
        },
        "suggested_templates": {
            "type": "array",
            "items": {"type": "string"},
        },
        "missing_fields": {"type": "array", "items": {"type": "string"}},
    },
}

ALLOWED_TEMPLATES = {"home", "content", "images", "contact"}
ALLOWED_MISSING_FIELDS = {"suggested_default_pages", "suggested_templates"}
ADDITIVE_KEYWORDS = (
    "add",
    "also add",
    "include",
    "plus",
    "too",
    "as well",
)
IMAGE_PAGE_KEYWORDS = {
    "gallery",
    "galleries",
    "project",
    "projects",
    "portfolio",
    "portfolios",
    "product",
    "products",
    "shop",
    "store",
    "storefront",
}
CONTACT_PAGE_KEYWORDS = {"contact"}
HOME_PAGE_KEYWORDS = {"home", "landing", "main"}


def summarize_starter_pages_card(
    *,
    admin_message: str,
    current_card_draft: dict[str, object] | None = None,
    context: OrionSiteProfileContext | None = None,
    topic: str | None = None,
    proposal_task: str | None = None,
) -> OrionSiteProfileSummary:
    model_input = _starter_pages_model_input(
        admin_message=admin_message,
        current_card_draft=current_card_draft,
        topic=topic,
        proposal_task=proposal_task,
    )

    model_result = run_orion_json_model(
        model_input=model_input,
        response_name="orion_site_profile_starter_pages_summary",
        json_schema=STARTER_PAGES_SUMMARY_SCHEMA,
        system_prompt=STARTER_PAGES_SUMMARY_SYSTEM_PROMPT,
    )

    if model_result.status == "completed" and model_result.output is not None:
        output = model_result.output
        return _summary_from_starter_pages_output(
            admin_message=admin_message,
            context=context,
            model_input={
                **model_input,
                "model": {
                    "provider": model_result.provider,
                    "name": model_result.model,
                    "usage": model_result.usage,
                },
            },
            output=output,
            model_status=model_result.status,
        )

    return _summary_from_starter_pages_output(
        admin_message=admin_message,
        context=context,
        model_input=model_input,
        output=_compact_starter_pages_draft(current_card_draft),
        model_status=model_result.status,
    )


def _starter_pages_model_input(
    *,
    admin_message: str,
    current_card_draft: dict[str, object] | None,
    topic: str | None,
    proposal_task: str | None,
) -> dict[str, object]:
    compact_draft = _compact_starter_pages_draft(current_card_draft)
    card_contract = _proposal_card_contract()
    base_input: dict[str, object] = {
        "task": proposal_task or "site_profile_starter_pages_summary",
        "step": "site_profile",
        "active_card": card_contract,
        "current_card_draft": compact_draft,
        "output_shape": {
            "suggested_default_pages": ["string"],
            "suggested_templates": ["home|content|images|contact"],
            "missing_fields": ["suggested_default_pages|suggested_templates"],
        },
        "rules": {
            "card_boundary": [
                "Extract only suggested_default_pages and suggested_templates.",
                "Do not extract site type, business type, primary work, audience, media roles, media collections, site name, logo, colors, fonts, theme, SEO, header, footer, or contact details.",
                "Use human page titles for suggested_default_pages, not template names or snake_case values.",
                "Use only home, content, images, and contact for suggested_templates.",
                "Preserve current_card_draft values unless the admin clearly changes or removes them.",
                "If the admin explicitly names launch pages, return exactly those pages unless additive merge applies from the current card draft.",
                "Do not automatically add Home, About, or Contact unless the admin names them or clearly asks Orion to choose default launch pages.",
            ],
            "template_rules": [
                "If the admin wants a landing or main page, use home.",
                "If the admin wants general information pages like About, Services, Menu, Story, or FAQ, use content.",
                "If the admin wants galleries, projects, products, artwork, menus with photos, or visual proof, use images.",
                "If the admin wants a way for visitors to reach them, use contact.",
            ],
            "missing_fields": [
                "This card can be skipped if the admin has no starter page preferences yet.",
                "Only mark a field missing when the admin clearly wants starter pages or templates configured but does not provide enough detail and does not ask Orion to choose.",
            ],
        },
        "admin_message": admin_message,
    }
    if topic:
        base_input["topic"] = topic

    if proposal_task == "site_profile_starter_pages_summary":
        base_input["proposal_handoff"] = {
            "card_key": "starter_pages",
            "focus_topic": topic,
            "current_page_count": len(_page_titles(compact_draft.get("suggested_default_pages"))),
        }
        return base_input

    return {
        **base_input,
        "page_context": site_profile_page_context_for_model(),
    }


def _proposal_card_contract() -> dict[str, object]:
    card_contract = card_contract_for_model()
    return {
        key: value
        for key, value in card_contract.items()
        if key != "out_of_scope"
    }


def _summary_from_starter_pages_output(
    *,
    admin_message: str,
    context: OrionSiteProfileContext | None,
    model_input: dict[str, object],
    output: dict[str, Any],
    model_status: str,
) -> OrionSiteProfileSummary:
    suggested_default_pages = _page_titles(output.get("suggested_default_pages"))
    suggested_templates = _template_list(output.get("suggested_templates"))
    missing_fields = _missing_fields(output.get("missing_fields"))
    current_card_draft = model_input.get("current_card_draft")
    draft = _compact_starter_pages_draft(
        current_card_draft if isinstance(current_card_draft, dict) else None
    )

    if _wants_additive_merge(admin_message, draft):
        suggested_default_pages = _merge_page_titles(
            draft.get("suggested_default_pages"),
            suggested_default_pages,
        )
        suggested_templates = _merge_templates(
            draft.get("suggested_templates"),
            suggested_templates,
            suggested_default_pages,
        )

    return OrionSiteProfileSummary(
        admin_message=admin_message,
        context=context,
        model_status=model_status,
        model_input={
            **model_input,
            "card_key": "starter_pages",
            "card_summary": {
                "suggested_default_pages": suggested_default_pages,
                "suggested_templates": suggested_templates,
                "missing_fields": missing_fields,
            },
        },
        suggested_default_pages=suggested_default_pages,
        suggested_templates=suggested_templates,
        missing_fields=missing_fields,
    )


def _compact_starter_pages_draft(value: dict[str, object] | None) -> dict[str, object]:
    draft = empty_card_summary()
    if not value:
        return draft

    draft["suggested_default_pages"] = _page_titles(value.get("suggested_default_pages"))
    draft["suggested_templates"] = _template_list(value.get("suggested_templates"))
    return draft


def _template_list(value: Any) -> list[str]:
    templates: list[str] = []
    for item in string_list(value):
        compact = item.strip().lower()
        if compact in ALLOWED_TEMPLATES and compact not in templates:
            templates.append(compact)
    return templates


def _page_titles(value: Any) -> list[str]:
    titles: list[str] = []
    for item in string_list(value):
        compact = " ".join(str(item).strip().split())
        if not compact:
            continue
        normalized = compact.title()
        if normalized not in titles:
            titles.append(normalized)
    return titles


def _missing_fields(value: Any) -> list[str]:
    fields: list[str] = []
    for item in string_list(value):
        compact = item.strip()
        if compact in ALLOWED_MISSING_FIELDS and compact not in fields:
            fields.append(compact)
    return fields


def _wants_additive_merge(admin_message: str, current_card_draft: dict[str, object]) -> bool:
    if not current_card_draft.get("suggested_default_pages"):
        return False

    normalized = " ".join(str(admin_message or "").strip().lower().split())
    if not normalized:
        return False

    return any(keyword in normalized for keyword in ADDITIVE_KEYWORDS)


def _merge_page_titles(existing_value: Any, new_titles: list[str]) -> list[str]:
    merged = _page_titles(existing_value)
    for title in new_titles:
        if title not in merged:
            merged.append(title)
    return merged


def _merge_templates(existing_value: Any, new_templates: list[str], page_titles: list[str]) -> list[str]:
    merged = _template_list(existing_value)

    for template in new_templates:
        if template not in merged:
            merged.append(template)

    for title in page_titles:
        template = _template_for_page_title(title)
        if template not in merged:
            merged.append(template)

    return merged


def _template_for_page_title(title: str) -> str:
    normalized = " ".join(str(title or "").strip().lower().split())
    if not normalized:
        return "content"
    if normalized in HOME_PAGE_KEYWORDS:
        return "home"
    if normalized in CONTACT_PAGE_KEYWORDS:
        return "contact"
    if normalized in IMAGE_PAGE_KEYWORDS:
        return "images"
    return "content"
