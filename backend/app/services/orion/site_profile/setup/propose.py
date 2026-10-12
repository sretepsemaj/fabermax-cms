from __future__ import annotations

from typing import Any

from app.core.logging import append_orion_runtime_event
from app.schemas.orion import OrionSiteProfileProposal, OrionSiteProfileSummary
from app.schemas.site_profile import DefaultPageDefinition
from app.services.orion.site_profile.cards import summarize_site_profile_card
from app.services.orion.site_profile.page_context import get_site_profile_context
from app.services.orion.site_profile.summary_state import merge_site_profile_summary
from app.services.site_profile._defaults import (
    get_site_profile_allowed_templates,
    get_site_profile_default_page_titles,
    get_site_profile_default_profile_context,
)
from app.services.site_profile._site_profile_types import (
    get_site_profile_type_label,
    infer_site_profile_type_key,
    site_profile_type_pages,
    site_profile_type_templates,
)

ALLOWED_SITE_PROFILE_TEMPLATES = set(get_site_profile_allowed_templates())

TEMPLATE_ALIASES = {
    "about": "content",
    "article": "content",
    "blog": "content",
    "gallery": "media",
    "landing": "home",
    "main": "home",
    "menu": "content",
    "minimal storefront": "media",
    "portfolio": "media",
    "service": "content",
    "services": "content",
    "shop": "media",
    "store": "media",
    "storefront": "media",
    "story": "content",
}


def propose_site_profile_post(
    *,
    admin_message: str,
    current_summary: OrionSiteProfileSummary | dict[str, object] | None = None,
    domain_key: str | None = None,
    card_key: str | None = None,
    topic: str | None = None,
    proposal_task: str | None = None,
    current_card_draft: dict[str, object] | None = None,
    request_id: str | None = None,
    workflow_id: str | None = None,
) -> tuple[OrionSiteProfileSummary, OrionSiteProfileProposal]:
    context = get_site_profile_context()
    resolved_card_key = card_key or "site_type"
    card_summary = summarize_site_profile_card(
        resolved_card_key,
        admin_message=admin_message,
        current_card_draft=current_card_draft,
        context=context,
        topic=topic,
        proposal_task=proposal_task,
    )
    _log_site_profile_proposal_payload(
        admin_message=admin_message,
        domain_key=domain_key or "site_profile",
        card_key=resolved_card_key,
        topic=topic,
        proposal_task=proposal_task,
        current_card_draft=current_card_draft,
        card_summary=card_summary,
        request_id=request_id,
        workflow_id=workflow_id,
    )
    merged_summary = merge_site_profile_summary(current_summary, card_summary)
    merged_summary.context = context
    proposal = propose_site_profile_from_summary(merged_summary)
    _log_site_profile_proposal_event(
        admin_message=admin_message,
        current_summary=current_summary,
        domain_key=domain_key or "site_profile",
        card_key=resolved_card_key,
        topic=topic,
        proposal_task=proposal_task,
        current_card_draft=current_card_draft,
        merged_summary=merged_summary,
        proposal=proposal,
        request_id=request_id,
        workflow_id=workflow_id,
    )
    return merged_summary, proposal


def _log_site_profile_proposal_payload(
    *,
    admin_message: str,
    domain_key: str,
    card_key: str,
    topic: str | None,
    proposal_task: str | None,
    current_card_draft: dict[str, object] | None,
    card_summary: OrionSiteProfileSummary,
    request_id: str | None,
    workflow_id: str | None,
) -> None:
    try:
        model_input = card_summary.model_input if isinstance(card_summary.model_input, dict) else {}
        append_orion_runtime_event(
            domain="site_profile",
            flow="setup",
            step="proposal",
            layer="payload",
            event_type="proposal.payload.service",
            request_id=request_id,
            workflow_id=workflow_id,
            card_key=card_key,
            input_data={
                "message": admin_message,
                "domain_key": domain_key,
                "card_key": card_key,
                "topic": topic,
                "proposal_task": proposal_task,
                "current_card_draft": current_card_draft,
            },
            context={
                "task": model_input.get("task"),
            },
            output_data={
                "model_input": model_input,
            },
        )
    except Exception:  # noqa: BLE001 - best-effort telemetry must not interrupt a request.
        return


def _log_site_profile_proposal_event(
    *,
    admin_message: str,
    current_summary: OrionSiteProfileSummary | dict[str, object] | None,
    domain_key: str,
    card_key: str,
    topic: str | None,
    proposal_task: str | None,
    current_card_draft: dict[str, object] | None,
    merged_summary: OrionSiteProfileSummary,
    proposal: OrionSiteProfileProposal,
    request_id: str | None,
    workflow_id: str | None,
) -> None:
    try:
        model_input = merged_summary.model_input if isinstance(merged_summary.model_input, dict) else {}
        model_meta = model_input.get("model")
        model = model_meta if isinstance(model_meta, dict) else {}
        page_context = model_input.get("page_context")
        compact_location: dict[str, Any] = {}
        if isinstance(page_context, dict):
            compact_location = {
                "domain_key": page_context.get("domain_key"),
                "page_key": page_context.get("page_key"),
            }
        append_orion_runtime_event(
            domain="site_profile",
            flow="setup",
            step="proposal",
            layer="service",
            event_type="proposal.service.response",
            request_id=request_id,
            workflow_id=workflow_id,
            card_key=card_key,
            input_data={
                "message": admin_message,
                "domain_key": domain_key,
                "card_key": card_key,
                "topic": topic,
                "proposal_task": proposal_task,
                "current_card_draft": current_card_draft,
                "has_current_summary": bool(current_summary),
            },
            context={
                "task": model_input.get("task"),
                "active_card_key": model_input.get("card_key"),
                "current_location": compact_location,
            },
            output_data={
                "card_summary": model_input.get("card_summary"),
                "summary": merged_summary,
                "proposal": proposal,
                "model_status": merged_summary.model_status,
            },
            model={
                "provider": model.get("provider"),
                "name": model.get("name"),
            },
            metrics={
                "input_tokens": model.get("usage", {}).get("input_tokens", 0) if isinstance(model.get("usage"), dict) else 0,
                "output_tokens": model.get("usage", {}).get("output_tokens", 0) if isinstance(model.get("usage"), dict) else 0,
                "usage": model.get("usage", {}) if isinstance(model.get("usage"), dict) else {},
            },
        )
    except Exception:  # noqa: BLE001 - do not recursively report through a failed log sink.
        return


def _page_template_for_title(title: str) -> str:
    normalized = title.strip().lower()
    if normalized in {"gallery", "listings", "portfolio", "shop", "stay", "work"}:
        return "media"
    if normalized == "home":
        return "home"
    if normalized == "contact":
        return "contact"
    return "content"


def _normalize_template_value(value: str) -> str:
    normalized = str(value or "").strip().lower().replace("_", "-")
    normalized = " ".join(normalized.split())
    return TEMPLATE_ALIASES.get(normalized, normalized)


def _sanitize_templates(values: list[str]) -> tuple[list[str], list[str]]:
    warnings: list[str] = []
    sanitized: list[str] = []

    for value in values:
        original = str(value or "").strip()
        if not original:
            continue
        normalized = _normalize_template_value(original)

        if normalized not in ALLOWED_SITE_PROFILE_TEMPLATES:
            warnings.append(f"Removed unsupported template: {original}")
            continue

        if normalized != original:
            warnings.append(f"Mapped template {original} to {normalized}")
        if normalized not in sanitized:
            sanitized.append(normalized)

    if not sanitized:
        sanitized = get_site_profile_allowed_templates()
        warnings.append("No supported templates returned; used Step 01 default template set")

    return sanitized, warnings


def _page_path_for_title(title: str) -> str:
    normalized = title.strip().lower()
    if normalized == "home":
        return "/"
    return f"/{normalized.replace(' ', '-')}"


def _label_for_profile_key(profile_key: str) -> str:
    compact = str(profile_key or "").strip().replace("-", "_").replace("/", "_")
    if not compact:
        return "Site Profile"

    words: list[str] = []
    for part in compact.split("_"):
        token = part.strip()
        if not token:
            continue
        lowered = token.lower()
        if lowered == "artist":
            words.append("General")
            continue
        if lowered == "portfolio":
            words.append("Website")
            continue
        words.append(token.capitalize())

    label = " ".join(words).strip()
    return label or "Site Profile"


def _tokenize_profile_value(value: str) -> str:
    compact = " ".join(str(value or "").strip().lower().replace("-", " ").replace("_", " ").replace("/", " ").split())
    if not compact:
        return ""
    return "_".join(part for part in compact.split(" ") if part)


def _base_already_implies_site_type(base: str, site_type: str) -> bool:
    if not base or not site_type:
        return False
    if base == site_type:
        return True
    return base.endswith(f"_{site_type}")


def _derived_profile_key(summary: OrionSiteProfileSummary, default_profile_key: str) -> str:
    explicit = _tokenize_profile_value(summary.suggested_profile_key)
    if explicit:
        return explicit

    site_type = _tokenize_profile_value(summary.site_type)
    business_type = _tokenize_profile_value(summary.business_type)
    primary_work = _tokenize_profile_value(summary.primary_work)
    base = business_type or primary_work

    if site_type == "services":
        return f"{base}_site" if base else "services_site"
    if site_type == "portfolio":
        return f"{base}_portfolio" if base else "portfolio_site"
    if site_type:
        if _base_already_implies_site_type(base, site_type):
            return base
        return f"{base}_{site_type}" if base and base != site_type else f"{site_type}_site"

    if base:
        return f"{base}_site"

    return default_profile_key


def _description_for_summary(summary: OrionSiteProfileSummary) -> str:
    primary_work = summary.primary_work.strip().lower()
    business_type = summary.business_type.strip()
    audience = summary.audience.strip().lower()

    if primary_work and business_type and audience:
        return f"Website for a {business_type} focused on {primary_work}, serving {audience}."
    if primary_work and business_type:
        return f"Website for a {business_type} focused on {primary_work}."
    if primary_work:
        return f"Website focused on {primary_work}."
    if business_type:
        return f"Website for a {business_type}."
    return "General website setup."


def _agent_notes_for_summary(summary: OrionSiteProfileSummary, site_profile_type_label: str) -> str:
    parts = [
        f"Starter setup: {site_profile_type_label}" if site_profile_type_label else "",
        f"Site type: {summary.site_type}" if summary.site_type else "",
        f"Business type: {summary.business_type}" if summary.business_type else "",
        f"Primary work: {summary.primary_work}" if summary.primary_work else "",
        f"Audience: {summary.audience}" if summary.audience else "",
    ]
    compact = [part for part in parts if part]
    return (
        "Use this confirmed Orion setup context to guide page creation, "
        f"template defaults, and launch navigation choices. This starter setup is only the initial structure and can change later in Pages. {'; '.join(compact)}"
    )


def propose_site_profile_from_summary(
    summary: OrionSiteProfileSummary,
) -> OrionSiteProfileProposal:
    default_profile = get_site_profile_default_profile_context()
    default_profile_key = str(default_profile.get("profile_key") or "general_website")
    profile_key = _derived_profile_key(summary, default_profile_key)
    site_profile_type_key = summary.site_profile_type_key or infer_site_profile_type_key(
        summary.admin_message,
        summary.site_type,
        summary.business_type,
        summary.primary_work,
    )
    site_profile_type_label = get_site_profile_type_label(site_profile_type_key)

    if summary.suggested_default_pages:
        default_pages = [
            DefaultPageDefinition(
                title=title,
                path=_page_path_for_title(title),
                template=_page_template_for_title(title),
            )
            for title in summary.suggested_default_pages
        ]
    else:
        default_pages = site_profile_type_pages(site_profile_type_key)
    if not default_pages:
        page_titles = get_site_profile_default_page_titles()
        default_pages = [
            DefaultPageDefinition(
                title=title,
                path=_page_path_for_title(title),
                template=_page_template_for_title(title),
            )
            for title in page_titles
        ]

    requested_templates = summary.suggested_templates or site_profile_type_templates(site_profile_type_key)
    if not requested_templates:
        requested_templates = [page.template for page in default_pages]
    enabled_templates, model_warnings = _sanitize_templates(requested_templates)

    return OrionSiteProfileProposal(
        profile_key=profile_key,
        profile_version="1",
        label=_label_for_profile_key(profile_key),
        description=_description_for_summary(summary),
        status="active",
        is_active=True,
        enabled_templates=enabled_templates,
        default_pages=default_pages,
        agent_notes=_agent_notes_for_summary(summary, site_profile_type_label),
        metadata={
            "site_profile_type_key": site_profile_type_key,
            "site_profile_type_label": site_profile_type_label,
            "site_type": summary.site_type,
            "business_type": summary.business_type,
            "primary_work": summary.primary_work,
            "audience": summary.audience,
            "deferred_to_site_config": summary.deferred_to_site_config,
            "model_warnings": model_warnings,
        },
    )
