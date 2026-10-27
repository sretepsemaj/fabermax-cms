from __future__ import annotations

import json
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[4]
I18N = REPO / "backend/app/i18n"
CARD = REPO / "frontend/src/features/customDomain/admin/components/DomainCard.astro"


def _labels(locale: str) -> dict[str, str]:
    return json.loads((I18N / locale / "admin/custom_domain.json").read_text(encoding="utf-8"))


def test_custom_domain_labels_exist_in_every_language() -> None:
    assert _labels("de").keys() == _labels("en").keys()


@pytest.mark.parametrize(("key", "value"), sorted(_labels("en").items()))
def test_the_domain_card_shows_each_english_label(key: str, value: str) -> None:
    assert f"t('{key}', '{value}')" in CARD.read_text(encoding="utf-8")
