from __future__ import annotations

import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[5]
I18N = REPO / "backend/app/i18n"
CARD = REPO / "frontend/src/admin/site-settings/admin/components/StyleGuideCard.astro"
ACTION = REPO / "frontend/src/admin/site-settings/admin/actions/style-guide.ts"


def _labels(locale: str) -> dict[str, str]:
    return json.loads((I18N / locale / "admin/site_config/style_guide.json").read_text(encoding="utf-8"))


def test_style_guide_labels_exist_in_every_language() -> None:
    assert _labels("de").keys() == _labels("en").keys()


def test_every_style_guide_label_is_used() -> None:
    used = CARD.read_text(encoding="utf-8") + ACTION.read_text(encoding="utf-8")

    assert [key for key in _labels("en") if f"'{key}'" not in used] == []
