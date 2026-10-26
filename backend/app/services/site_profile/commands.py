from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import SiteProfile
from app.schemas.site_profile import SiteProfileRead, SiteProfileReplace
from app.services.i18n.loader import load_i18n_messages
from app.services.i18n.locales import require_known_locales
from app.services.site_profile._defaults import default_general_website_profile
from app.services.site_profile._serializers import serialize_site_profile
from app.services.site_profile._starter_pages import (
    sync_starter_pages_for_site_profile_type,
)
from app.services.site_profile._vocabulary import sanitize_media_roles
from app.services.sites.context import active_site_id


def create_default_site_profile_row(db: Session) -> SiteProfile:
    data = default_general_website_profile()
    row = SiteProfile(
        site_id=active_site_id(db),
        profile_key=data["profile_key"],
        profile_version=data["profile_version"],
        label=data["label"],
        description=data["description"],
        status=data["status"],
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
    row = db.execute(
        select(SiteProfile).where(SiteProfile.site_id == active_site_id(db))
    ).scalar_one_or_none()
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


def replace_site_profile(
    db: Session,
    payload: SiteProfileReplace,
) -> SiteProfileRead:
    localization = payload.localization
    require_known_locales(
        [localization.admin_locale, localization.fallback_locale, *localization.enabled_locales]
    )
    row = ensure_site_profile_row(db)
    media_roles, _media_role_warnings = sanitize_media_roles(payload.media_vocabulary.roles)
    media_vocabulary = payload.media_vocabulary.model_dump()
    media_vocabulary["roles"] = media_roles

    row.profile_key = payload.profile_key
    row.profile_version = payload.profile_version
    row.label = payload.label
    row.description = payload.description
    row.status = payload.status
    row.media_vocabulary_json = media_vocabulary
    row.localization_json = localization.model_dump()
    row.template_defaults_json = payload.template_defaults
    row.setup_questions_json = [question.model_dump() for question in payload.setup_questions]
    row.agent_notes = payload.agent_notes
    metadata = dict(payload.metadata or {})

    site_profile_type_key = metadata.get("site_profile_type_key") or metadata.get("starter_category_key")
    starter_page_paths = metadata.get("starter_page_paths")
    i18n_messages = load_i18n_messages(
        locale=localization.admin_locale,
        fallback_locale=localization.fallback_locale,
        namespaces=["admin/site_profile/starter_setup"],
    )
    sync_result = sync_starter_pages_for_site_profile_type(
        db,
        site_profile_type_key=str(site_profile_type_key) if isinstance(site_profile_type_key, str) else None,
        managed_paths=starter_page_paths if isinstance(starter_page_paths, list) else None,
        i18n_messages=i18n_messages,
    )
    if isinstance(site_profile_type_key, str) and site_profile_type_key:
        metadata["site_profile_type_key"] = site_profile_type_key
    else:
        metadata.pop("site_profile_type_key", None)
    metadata.pop("starter_category_key", None)
    metadata["starter_page_paths"] = sync_result.get("managed_paths", [])
    row.metadata_json = metadata

    db.commit()
    db.refresh(row)

    return serialize_site_profile(row)


def update_admin_locale(db: Session, admin_locale: str) -> SiteProfileRead:
    """Set only the admin UI locale. The caller has checked that it is enabled."""
    row = ensure_site_profile_row(db)
    row.localization_json = {**(row.localization_json or {}), "admin_locale": admin_locale}
    db.commit()
    db.refresh(row)
    return serialize_site_profile(row)
