from __future__ import annotations

from sqlalchemy.orm import Session

from app.models import SiteProfile
from app.schemas.site_profile import SiteProfileRead, SiteProfileUpdate
from app.services.site_profile._serializers import serialize_site_profile
from app.services.site_profile._defaults import default_general_website_profile
from app.services.site_profile._starter_pages import sync_starter_pages_for_category
from app.services.site_profile._vocabulary import sanitize_media_roles


def create_default_site_profile_row(db: Session) -> SiteProfile:
    data = default_general_website_profile()
    row = SiteProfile(
        id=1,
        profile_key=data["profile_key"],
        profile_version=data["profile_version"],
        label=data["label"],
        description=data["description"],
        status=data["status"],
        is_active=data["is_active"],
        media_vocabulary_json=data["media_vocabulary"],
        localization_json=data["localization"],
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
        defaults = default_general_website_profile()
        changed = False

        localization = dict(row.localization_json or {})
        for key, value in defaults["localization"].items():
            if key not in localization:
                localization[key] = value
                changed = True
        row.localization_json = localization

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
    media_roles, _media_role_warnings = sanitize_media_roles(payload.media_vocabulary.roles)
    media_vocabulary = payload.media_vocabulary.model_dump()
    media_vocabulary["roles"] = media_roles

    row.profile_key = payload.profile_key
    row.profile_version = payload.profile_version
    row.label = payload.label
    row.description = payload.description
    row.status = payload.status
    row.is_active = payload.is_active
    row.media_vocabulary_json = media_vocabulary
    if "localization" in payload_fields:
        row.localization_json = payload.localization.model_dump()
    row.template_defaults_json = payload.template_defaults
    row.setup_questions_json = [question.model_dump() for question in payload.setup_questions]
    row.agent_notes = payload.agent_notes
    metadata = dict(payload.metadata or {})

    starter_category_key = metadata.get("starter_category_key")
    starter_page_paths = metadata.get("starter_page_paths")
    sync_result = sync_starter_pages_for_category(
        db,
        starter_category_key=str(starter_category_key) if isinstance(starter_category_key, str) else None,
        managed_paths=starter_page_paths if isinstance(starter_page_paths, list) else None,
    )
    metadata["starter_page_paths"] = sync_result.get("managed_paths", [])
    row.metadata_json = metadata

    db.commit()
    db.refresh(row)

    return serialize_site_profile(row)
