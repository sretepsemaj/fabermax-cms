from __future__ import annotations

from collections.abc import Callable
from typing import Any, Literal, NotRequired, Required, TypedDict


class PageTemplateFieldOption(TypedDict):
    value: str
    label: str


class PageTemplateField(TypedDict):
    name: str
    label: str
    input: Literal["text", "textarea", "email", "select"]
    description: NotRequired[str]
    default: NotRequired[str]
    placeholder: NotRequired[str]
    rows: NotRequired[int]
    options: NotRequired[list[PageTemplateFieldOption]]
    ui: NotRequired[str]


class PageTemplateMetadata(TypedDict):
    value: Required[str]
    label: Required[str]
    description: Required[str]
    structured_fields: Required[list[PageTemplateField]]


class PageTemplateDefinition(TypedDict):
    value: str
    metadata: PageTemplateMetadata
    get_default_content: Callable[[], Any]
    normalize_content: Callable[[Any], Any]
