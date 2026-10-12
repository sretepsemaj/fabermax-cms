from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.i18n import AdminLanguageUpdate
from app.schemas.site_profile import SiteProfileRead
from app.services.site_profile._serializers import serialize_site_profile
from app.services.site_profile.commands import ensure_site_profile_row


def update_admin_language(
    db: Session,
    payload: AdminLanguageUpdate,
) -> SiteProfileRead:
    row = ensure_site_profile_row(db)
    localization = dict(row.localization_json or {})
    enabled_locales = [
        str(locale).strip().lower()
        for locale in localization.get("enabled_locales", [])
        if str(locale).strip()
    ] or ["en"]
    requested_locale = payload.admin_locale.strip().lower()

    if requested_locale in enabled_locales:
        localization["admin_locale"] = requested_locale

    row.localization_json = localization
    db.commit()
    db.refresh(row)

    return serialize_site_profile(row)
