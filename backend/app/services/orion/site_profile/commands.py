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
from app.services.site_profile.commands import update_site_profile
from app.services.site_profile.queries import get_site_profile


def _page_template_for_title(title: str) -> str:
    normalized = title.strip().lower()
    if normalized == "gallery":
        return "images"
    if normalized == "home":
        return "home"
    return "content"


def _page_path_for_title(title: str) -> str:
    normalized = title.strip().lower()
    if normalized == "home":
        return "/"
    return f"/{normalized.replace(' ', '-')}"


def _description_for_summary(summary: OrionSiteProfileSummary) -> str:
    work = summary.work.strip().lower()
    business_type = summary.business_type.strip()
    audience = summary.audience.strip().lower()

    if work and business_type and audience:
        return f"Portfolio site for a {work} {business_type} serving {audience}."
    if work and business_type:
        return f"Portfolio site for a {work} {business_type}."
    return "Portfolio site for an artist, maker, or studio."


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

    return OrionSiteProfileProposal(
        profile_key=summary.suggested_profile_key or "artist_portfolio",
        profile_version="1",
        label="Artist Portfolio",
        description=_description_for_summary(summary),
        status="active",
        is_active=True,
        asset_vocabulary=AssetVocabulary(
            roles=summary.suggested_asset_roles,
            collections=summary.suggested_collections,
        ),
        enabled_templates=summary.suggested_templates,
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
        },
    )


def apply_site_profile_proposal(
    db: Session,
    proposal: OrionSiteProfileProposal,
) -> SiteProfileRead:
    current = get_site_profile(db)
    metadata = dict(current.metadata or {})
    metadata.update(proposal.metadata or {})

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
