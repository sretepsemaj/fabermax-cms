from __future__ import annotations

from typing import cast
from unittest.mock import patch

from app.services.orion.model.client import OrionModelResult
from app.services.orion.site_profile.cards.starter_pages.summary import (
    summarize_starter_pages_card,
)


def test_additive_starter_pages_message_appends_to_existing_draft() -> None:
    draft = cast(
        dict[str, object],
        {
        "suggested_default_pages": ["Home", "About", "Contact"],
        "suggested_templates": ["home", "content", "contact"],
        },
    )

    model_result = OrionModelResult(
        provider="test",
        model="test",
        status="completed",
        output={
            "suggested_default_pages": ["Projects", "Services"],
            "suggested_templates": ["images", "content"],
            "missing_fields": [],
        },
    )

    with patch(
        "app.services.orion.site_profile.cards.starter_pages.summary.run_orion_json_model",
        return_value=model_result,
    ):
        summary = summarize_starter_pages_card(
            admin_message="can you add projects and services page too?",
            current_card_draft=draft,
        )

    assert summary.suggested_default_pages == ["Home", "About", "Contact", "Projects", "Services"]
    assert summary.suggested_templates == ["home", "content", "contact", "images"]
    assert summary.missing_fields == []


def test_non_additive_starter_pages_message_replaces_existing_draft() -> None:
    draft = cast(
        dict[str, object],
        {
        "suggested_default_pages": ["Home", "About", "Contact"],
        "suggested_templates": ["home", "content", "contact"],
        },
    )

    model_result = OrionModelResult(
        provider="test",
        model="test",
        status="completed",
        output={
            "suggested_default_pages": ["Projects", "Services"],
            "suggested_templates": ["images", "content"],
            "missing_fields": [],
        },
    )

    with patch(
        "app.services.orion.site_profile.cards.starter_pages.summary.run_orion_json_model",
        return_value=model_result,
    ):
        summary = summarize_starter_pages_card(
            admin_message="projects and services",
            current_card_draft=draft,
        )

    assert summary.suggested_default_pages == ["Projects", "Services"]
    assert summary.suggested_templates == ["images", "content"]
    assert summary.missing_fields == []
