from __future__ import annotations

import pytest

from app.services.site_config.palette.contrast import contrast, mix, normalize_hex


@pytest.mark.parametrize(
    ("value", "expected"),
    [("#1E40AF", "#1e40af"), ("#abc", "#aabbcc"), (" #ffffff ", "#ffffff"), ("blue", None), ("#12345", None), (None, None)],
)
def test_normalize_hex_reads_only_hex_codes(value: object, expected: str | None) -> None:
    assert normalize_hex(value) == expected


def test_contrast_of_black_on_white_is_21() -> None:
    assert round(contrast("#000000", "#ffffff"), 1) == 21.0


def test_contrast_is_the_same_both_ways() -> None:
    assert contrast("#1e40af", "#fafaf7") == contrast("#fafaf7", "#1e40af")


def test_mix_works_like_css_color_mix() -> None:
    assert mix("#000000", "#ffffff", 0.5) == "#808080"
