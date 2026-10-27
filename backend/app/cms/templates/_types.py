from __future__ import annotations

from collections.abc import Callable
from copy import deepcopy
from dataclasses import dataclass
from typing import Any, Literal

from pydantic import BaseModel

from app.schemas.page_templates import PageTemplateValue

# Templates in the same family share a content shape, so their content can be
# carried over on a template change. "sections" is page.sections.v1.
ContentFamily = Literal["sections", "media", "custom"]


@dataclass(frozen=True)
class PageTemplateDefinition:
    value: PageTemplateValue
    label: str
    description: str
    family: ContentFamily
    default_content: dict[str, Any]
    # Validates submitted content and returns what is stored. Raises
    # pydantic.ValidationError when the content does not fit the template.
    validate_content: Callable[[dict[str, Any]], dict[str, Any]]
    content_schema: Callable[[], dict[str, Any]]

    def get_default_content(self) -> dict[str, Any]:
        return deepcopy(self.default_content)


def model_validator_for(
    model: type[BaseModel], *, fill_defaults: bool = False
) -> Callable[[dict[str, Any]], dict[str, Any]]:
    """Validate content with `model` and return it as JSON-ready data.

    Without `fill_defaults` only the keys that were sent are returned, so
    valid content is stored exactly as submitted.
    """

    def validate(content: dict[str, Any]) -> dict[str, Any]:
        return model.model_validate(content).model_dump(
            mode="json", by_alias=True, exclude_unset=not fill_defaults
        )

    return validate


def model_schema_for(model: type[BaseModel]) -> Callable[[], dict[str, Any]]:
    def schema() -> dict[str, Any]:
        return model.model_json_schema(by_alias=True)

    return schema
