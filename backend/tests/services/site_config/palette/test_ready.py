from __future__ import annotations

import pytest

from app.services.site_config.palette import (
    READY_PALETTES,
    palette_problems,
    ready_palette_list,
)


@pytest.mark.parametrize("ready", READY_PALETTES, ids=lambda ready: ready["key"])
def test_every_ready_palette_passes_the_palette_check(ready: dict) -> None:
    assert palette_problems(ready["colors"]) == []


def test_ready_palette_keys_are_unique() -> None:
    keys = [ready["key"] for ready in READY_PALETTES]

    assert len(keys) == len(set(keys))


def test_ready_palettes_come_in_light_and_dark() -> None:
    assert {ready["mode"] for ready in READY_PALETTES} == {"light", "dark"}


def test_ready_palette_list_gives_each_palette_as_stored_with_its_worked_out_colors() -> None:
    first = ready_palette_list()[0]

    assert first["palette"]["source"] == "ready"
    assert first["palette"]["ready_key"] == first["key"]
    assert first["palette"]["worked_out"] is not None
