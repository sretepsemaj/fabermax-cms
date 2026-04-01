from __future__ import annotations

from typing import Any, Callable, Literal, TypedDict


class PageTemplateFieldOption(TypedDict, total=False):
    value: str
    label: str
    ui: str


class PageTemplateField(TypedDict, total=False):
    name: str
    label: str
    input: Literal["text", "textarea", "email", "select"]
    description: str
    default: str
    placeholder: str
    rows: int
    options: list[PageTemplateFieldOption]
    ui: str


class PageTemplateMetadata(TypedDict):
    value: str
    label: str
    description: str
    structured_fields: list[PageTemplateField]


class PageTemplateDefinition(TypedDict):
    value: str
    metadata: PageTemplateMetadata
    get_default_content: Callable[[], Any]
    normalize_content: Callable[[Any], Any]
