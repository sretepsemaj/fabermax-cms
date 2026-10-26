from __future__ import annotations

from app.services.errors import DomainError


class LocaleError(DomainError):
    """A locale the admin UI cannot use: no translations exist, or it is not enabled."""


def locale_unknown(locale: str) -> LocaleError:
    return LocaleError(
        code="ADMIN_I18N_LOCALE_UNKNOWN",
        message=f"Unknown locale: {locale or 'empty'}",
        status_code=422,
    )


def locale_not_enabled(locale: str) -> LocaleError:
    return LocaleError(
        code="ADMIN_I18N_LOCALE_NOT_ENABLED",
        message=f"Locale is not enabled for this site: {locale or 'empty'}",
        status_code=422,
    )
