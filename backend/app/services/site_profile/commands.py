from __future__ import annotations

from sqlalchemy.orm import Session

from app.models import SiteProfile
from app.schemas.site_profile import SiteProfileRead, SiteProfileUpdate
from app.services.site_profile._serializers import serialize_site_profile
from app.services.site_profile._defaults import default_artist_portfolio_profile
from app.services.site_profile._vocabulary import sanitize_asset_roles


def create_default_site_profile_row(db: Session) -> SiteProfile:
    data = default_artist_portfolio_profile()
    row = SiteProfile(
        id=1,
        profile_key=data["profile_key"],
        profile_version=data["profile_version"],
        label=data["label"],
        description=data["description"],
        status=data["status"],
        is_active=data["is_active"],
        asset_vocabulary_json=data["asset_vocabulary"],
        localization_json=data["localization"],
        enabled_templates_json=data["enabled_templates"],
        default_pages_json=data["default_pages"],
        template_defaults_json=data["template_defaults"],
        setup_questions_json=data["setup_questions"],
        agent_notes=data["agent_notes"],
        metadata_json=data["metadata"],
    )
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def ensure_site_profile_row(db: Session) -> SiteProfile:
    row = db.get(SiteProfile, 1)
    if row is not None:
        defaults = default_artist_portfolio_profile()
        changed = False

        enabled_templates = list(row.enabled_templates_json or [])
        for template in defaults["enabled_templates"]:
            if template not in enabled_templates:
                enabled_templates.append(template)
                changed = True
        row.enabled_templates_json = enabled_templates

        localization = dict(row.localization_json or {})
        for key, value in defaults["localization"].items():
            if key not in localization:
                localization[key] = value
                changed = True
        row.localization_json = localization

        default_pages = list(row.default_pages_json or [])
        existing_default_paths = {
            str(page.get("path", "")).strip()
            for page in default_pages
            if isinstance(page, dict)
        }
        for page in defaults["default_pages"]:
            if page["path"] not in existing_default_paths:
                default_pages.append(page)
                changed = True
        row.default_pages_json = default_pages

        template_defaults = dict(row.template_defaults_json or {})
        for template, value in defaults["template_defaults"].items():
            if template not in template_defaults:
                template_defaults[template] = value
                changed = True
        row.template_defaults_json = template_defaults

        if changed:
            db.commit()
            db.refresh(row)
        return row

    return create_default_site_profile_row(db)


def update_site_profile(
    db: Session,
    payload: SiteProfileUpdate,
) -> SiteProfileRead:
    row = ensure_site_profile_row(db)
    payload_fields = getattr(payload, "model_fields_set", set())
    asset_roles, _asset_role_warnings = sanitize_asset_roles(payload.asset_vocabulary.roles)
    asset_vocabulary = payload.asset_vocabulary.model_dump()
    asset_vocabulary["roles"] = asset_roles

    row.profile_key = payload.profile_key
    row.profile_version = payload.profile_version
    row.label = payload.label
    row.description = payload.description
    row.status = payload.status
    row.is_active = payload.is_active
    row.asset_vocabulary_json = asset_vocabulary
    if "localization" in payload_fields:
        row.localization_json = payload.localization.model_dump()
    row.enabled_templates_json = payload.enabled_templates
    row.default_pages_json = [page.model_dump() for page in payload.default_pages]
    row.template_defaults_json = payload.template_defaults
    row.setup_questions_json = [question.model_dump() for question in payload.setup_questions]
    row.agent_notes = payload.agent_notes
    row.metadata_json = payload.metadata

    db.commit()
    db.refresh(row)

    return serialize_site_profile(row)
