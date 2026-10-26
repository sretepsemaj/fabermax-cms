from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.i18n import AdminLanguageUpdate
from app.schemas.site_profile import SiteProfileRead
from app.services.i18n.locales import require_enabled_locale
from app.services.site_profile.commands import update_admin_locale
from app.services.site_profile.queries import get_site_profile


def update_admin_language(
    db: Session,
    payload: AdminLanguageUpdate,
) -> SiteProfileRead:
    enabled_locales = get_site_profile(db).localization.enabled_locales
    require_enabled_locale(payload.admin_locale, enabled_locales)
    return update_admin_locale(db, payload.admin_locale)
