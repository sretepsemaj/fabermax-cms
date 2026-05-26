from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.orion import OrionSiteProfileProposal, OrionSiteProfileSummary
from app.schemas.site_profile import (
    AssetVocabulary,
    DefaultPageDefinition,
    SetupQuestion,
    SiteProfileRead,
    SiteProfileUpdate,
)
from app.services.orion.site_profile.pages import ensure_site_profile_default_pages
from app.services.orion.site_profile.vocabulary import sanitize_asset_roles
from app.services.site_profile.commands import update_site_profile
from app.services.site_profile.queries import get_site_profile

ALLOWED_SITE_PROFILE_TEMPLATES = {"home", "content", "images", "contact"}

TEMPLATE_ALIASES = {
    "about": "content",
    "article": "content",
    "blog": "content",
    "gallery": "images",
    "landing": "home",
    "main": "home",
    "menu": "content",
    "minimal storefront": "images",
    "portfolio": "images",
    "service": "content",
    "services": "content",
    "shop": "images",
    "store": "images",
    "storefront": "images",
    "story": "content",
}

COLLECTION_PAGE_OR_SYSTEM_LABELS = {
    "about",
    "contact",
    "footer",
    "gallery",
    "header",
    "home",
    "navigation",
    "page",
    "pages",
    "seo",
}


def _page_template_for_title(title: str) -> str:
    normalized = title.strip().lower()
    if normalized == "gallery":
        return "images"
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
        sanitized = ["home", "content", "images", "contact"]
        warnings.append("No supported templates returned; used default template set")

    return sanitized, warnings


def _normalize_label(value: str) -> str:
    return str(value or "").strip().lower().replace("-", "_").replace(" ", "_")


def _vocabulary_warnings(
    summary: OrionSiteProfileSummary,
    *,
    asset_roles: list[str] | None = None,
) -> list[str]:
    warnings: list[str] = []
    roles = [_normalize_label(role) for role in (asset_roles or summary.suggested_asset_roles)]
    collections = [_normalize_label(collection) for collection in summary.suggested_collections]
    collection_set = set(collections)

    for role in roles:
        if not role:
            continue
        if role in COLLECTION_PAGE_OR_SYSTEM_LABELS:
            warnings.append(f"Asset role looks like a page/system label: {role}")
        if role in collection_set:
            warnings.append(f"Asset role duplicates a collection label: {role}")
        if not (role.endswith("_image") or role.endswith("_file")):
            warnings.append(f"Asset role may need a usage suffix such as _image or _file: {role}")

    role_bases = {
        role.removesuffix("_image").removesuffix("_file")
        for role in roles
        if role
    }

    for collection in collections:
        if not collection:
            continue
        if collection in COLLECTION_PAGE_OR_SYSTEM_LABELS:
            warnings.append(f"Collection looks like a page/system label: {collection}")
        if collection.endswith("_image") or collection.endswith("_file"):
            warnings.append(f"Collection looks like an asset role: {collection}")
        if collection in role_bases:
            warnings.append(f"Collection duplicates an asset role base label: {collection}")

    return warnings


def _page_path_for_title(title: str) -> str:
    normalized = title.strip().lower()
    if normalized == "home":
        return "/"
    return f"/{normalized.replace(' ', '-')}"


def _label_for_profile_key(profile_key: str) -> str:
    compact = str(profile_key or "").strip().replace("-", "_")
    if not compact:
        return "Site Profile"
    return " ".join(part.capitalize() for part in compact.split("_") if part)


def _description_for_summary(summary: OrionSiteProfileSummary) -> str:
    work = summary.work.strip().lower()
    business_type = summary.business_type.strip()
    audience = summary.audience.strip().lower()

    if work and business_type and audience:
        return f"Website for a {business_type} focused on {work}, serving {audience}."
    if work and business_type:
        return f"Website for a {business_type} focused on {work}."
    if work:
        return f"Website focused on {work}."
    if business_type:
        return f"Website for a {business_type}."
    return "General website setup."


def _agent_notes_for_summary(summary: OrionSiteProfileSummary) -> str:
    parts = [
        f"Site type: {summary.site_type}" if summary.site_type else "",
        f"Business type: {summary.business_type}" if summary.business_type else "",
        f"Work: {summary.work}" if summary.work else "",
        f"Audience: {summary.audience}" if summary.audience else "",
        f"Tone: {', '.join(summary.tone)}" if summary.tone else "",
    ]
    compact = [part for part in parts if part]
    return (
        "Use this confirmed Orion setup context to guide page creation, "
        f"asset labeling, and template defaults. {'; '.join(compact)}"
    )


def propose_site_profile_from_summary(
    summary: OrionSiteProfileSummary,
) -> OrionSiteProfileProposal:
    page_titles = summary.suggested_default_pages or ["Home", "Gallery", "About"]
    enabled_templates, model_warnings = _sanitize_templates(summary.suggested_templates)
    asset_roles, asset_role_warnings = sanitize_asset_roles(summary.suggested_asset_roles)
    model_warnings.extend(asset_role_warnings)
    model_warnings.extend(_vocabulary_warnings(summary, asset_roles=asset_roles))

    return OrionSiteProfileProposal(
        profile_key=summary.suggested_profile_key or "artist_portfolio",
        profile_version="1",
        label=_label_for_profile_key(summary.suggested_profile_key or "artist_portfolio"),
        description=_description_for_summary(summary),
        status="active",
        is_active=True,
        asset_vocabulary=AssetVocabulary(
            roles=asset_roles,
            collections=summary.suggested_collections,
        ),
        enabled_templates=enabled_templates,
        default_pages=[
            DefaultPageDefinition(
                title=title,
                path=_page_path_for_title(title),
                template=_page_template_for_title(title),
            )
            for title in page_titles
        ],
        setup_questions=[
            SetupQuestion(
                key="collections",
                question="What kinds of work should the gallery organize?",
                examples=summary.suggested_collections,
            )
        ],
        agent_notes=_agent_notes_for_summary(summary),
        metadata={
            "orion_summary": summary.model_dump(),
            "deferred_to_site_settings": summary.deferred_to_site_settings,
            "model_warnings": model_warnings,
        },
    )


def apply_site_profile_proposal(
    db: Session,
    proposal: OrionSiteProfileProposal,
) -> SiteProfileRead:
    current = get_site_profile(db)
    default_pages_result = ensure_site_profile_default_pages(db, proposal)
    metadata = dict(current.metadata or {})
    metadata.update(proposal.metadata or {})
    metadata["orion_default_pages"] = default_pages_result

    payload = SiteProfileUpdate(
        profile_key=proposal.profile_key,
        profile_version=proposal.profile_version,
        label=proposal.label,
        description=proposal.description,
        status=proposal.status,
        is_active=proposal.is_active,
        asset_vocabulary=proposal.asset_vocabulary,
        localization=current.localization,
        enabled_templates=proposal.enabled_templates,
        default_pages=proposal.default_pages,
        template_defaults=current.template_defaults,
        setup_questions=proposal.setup_questions,
        agent_notes=proposal.agent_notes,
        metadata=metadata,
    )

    return update_site_profile(db, payload)
