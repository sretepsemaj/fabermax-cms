from __future__ import annotations

from sqlalchemy.orm import Session

from app.schemas.i18n import I18nMessagesData
from app.services.i18n.loader import load_i18n_messages
from app.services.site_profile.queries import get_site_profile


def _parse_namespaces(value: str) -> list[str]:
    namespaces: list[str] = []
    seen = set()

    for item in str(value or "").split(","):
        namespace = item.strip()
        if not namespace or namespace in seen:
            continue
        namespaces.append(namespace)
        seen.add(namespace)

    return namespaces


def get_admin_i18n_message_data(
    db: Session,
    *,
    namespaces: str,
    locale: str | None = None,
) -> I18nMessagesData:
    profile = get_site_profile(db)
    localization = profile.localization
    requested_locale = str(locale or localization.admin_locale or "").strip().lower()
    fallback_locale = str(localization.fallback_locale or "en").strip().lower() or "en"
    enabled_locales = {str(item).strip().lower() for item in localization.enabled_locales}

    active_locale = requested_locale or fallback_locale
    if enabled_locales and active_locale not in enabled_locales:
        active_locale = fallback_locale

    namespace_list = _parse_namespaces(namespaces)
    messages = load_i18n_messages(
        locale=active_locale,
        fallback_locale=fallback_locale,
        namespaces=namespace_list,
    )

    return I18nMessagesData(
        locale=active_locale,
        fallback_locale=fallback_locale,
        namespaces=namespace_list,
        messages=messages,
    )
