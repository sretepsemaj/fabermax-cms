from __future__ import annotations

import pytest

from app.services.i18n.errors import LocaleError
from app.services.i18n.locales import (
    available_locales,
    require_enabled_locale,
    require_known_locales,
)


def test_available_locales_are_the_translation_directories() -> None:
    assert available_locales() == {"en", "de"}


def test_require_known_locales_rejects_locale_without_translations() -> None:
    with pytest.raises(LocaleError) as excinfo:
        require_known_locales(["en", "fr"])

    assert excinfo.value.code == "ADMIN_I18N_LOCALE_UNKNOWN"


def test_require_enabled_locale_rejects_disabled_locale() -> None:
    with pytest.raises(LocaleError) as excinfo:
        require_enabled_locale("de", ["en"])

    assert excinfo.value.code == "ADMIN_I18N_LOCALE_NOT_ENABLED"


def test_require_enabled_locale_matches_stored_locales_case_insensitively() -> None:
    require_enabled_locale("de", ["EN", " De "])
