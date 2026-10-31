from __future__ import annotations

import pytest

from app.services.errors import DomainError
from app.services.site_config._defaults import default_site_config
from app.services.site_config.palette import (
    check_palette,
    palette_from_site_colors,
    palette_problems,
)

PALETTE = {
    "background": "#fafaf7",
    "surface": "#f1f0ea",
    "text": "#16181d",
    "soft_text": "#5b6170",
    "brand": "#1e40af",
    "accent": "#b45309",
    "dark": "#16181d",
}


def test_a_readable_palette_has_no_problems() -> None:
    assert palette_problems(PALETTE) == []


def test_the_new_site_colors_make_a_readable_palette() -> None:
    palette = palette_from_site_colors(default_site_config()["theme"]["colors"])

    assert palette_problems(palette) == []


def test_pale_text_on_the_background_is_a_problem() -> None:
    problems = palette_problems({**PALETTE, "soft_text": "#d0d0d0"})

    assert [problem.loc[-1] for problem in problems] == ["soft_text"]
    assert problems[0].msg.startswith("Soft text is hard to read on Background")


def test_each_missing_color_is_a_problem() -> None:
    problems = palette_problems({key: value for key, value in PALETTE.items() if key not in ("brand", "dark")})

    assert [problem.loc[-1] for problem in problems] == ["brand", "dark"]


def test_check_palette_refuses_an_unreadable_palette() -> None:
    with pytest.raises(DomainError) as error:
        check_palette({**PALETTE, "text": "#eeeeee"})

    assert error.value.code == "PALETTE_UNREADABLE"
    assert error.value.status_code == 422


def test_check_palette_skips_a_palette_read_from_the_site_colors() -> None:
    check_palette({"source": "site_colors"})


def test_check_palette_refuses_an_unknown_ready_palette() -> None:
    with pytest.raises(DomainError) as error:
        check_palette({**PALETTE, "source": "ready", "ready_key": "nope"})

    assert error.value.details is not None
    assert error.value.details[-1].loc[-1] == "ready_key"
