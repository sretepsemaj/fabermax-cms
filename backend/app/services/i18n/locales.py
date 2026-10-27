from __future__ import annotations

from collections.abc import Iterable

from app.services.i18n.errors import locale_not_enabled, locale_unknown
from app.services.i18n.loader import I18N_ROOT


def available_locales() -> set[str]:
    """Locales that have a translation directory under app/i18n."""
    return {
        path.name
        for path in I18N_ROOT.iterdir()
        if path.is_dir() and not path.name.startswith(("_", "."))
    }


def require_known_locales(locales: Iterable[str]) -> None:
    known = available_locales()
    for locale in locales:
        if locale not in known:
            raise locale_unknown(locale)


def require_enabled_locale(locale: str, enabled_locales: Iterable[str]) -> None:
    require_known_locales([locale])
    # Stored rows written before validation may differ in case or spacing.
    if locale not in {str(item).strip().lower() for item in enabled_locales}:
        raise locale_not_enabled(locale)
