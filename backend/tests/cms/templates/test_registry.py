from __future__ import annotations

from typing import get_args

from app.cms.templates import _registry as template_registry
from app.schemas.page_templates import PageTemplateValue


def test_registry_lists_every_template_in_the_literal() -> None:
    values = [definition.value for definition in template_registry.list_templates()]

    assert sorted(values) == sorted(get_args(PageTemplateValue))


def test_get_template_ignores_case_and_spaces() -> None:
    definition = template_registry.get_template("  Media ")

    assert definition is not None and definition.value == "media"


def test_get_unknown_template_returns_none() -> None:
    assert template_registry.get_template("photos") is None
