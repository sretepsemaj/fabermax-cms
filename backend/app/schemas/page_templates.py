from __future__ import annotations

from typing import TYPE_CHECKING, Annotated, Any, Literal

from pydantic import BaseModel, BeforeValidator

# Every page template. app/cms/templates/_registry.py refuses to load when
# this list and the registry disagree.
PageTemplateValue = Literal["home", "contact", "content", "media", "custom"]


def _normalize_template(value: Any) -> Any:
    # Template names are matched case-insensitively and without surrounding spaces.
    return value.strip().lower() if isinstance(value, str) else value


if TYPE_CHECKING:
    # Callers such as the site profile starter pages pass a template name held
    # in a plain str; validation still rejects any name not in the Literal.
    PageTemplateInput = str
else:
    PageTemplateInput = Annotated[PageTemplateValue, BeforeValidator(_normalize_template)]


class PageTemplateRead(BaseModel):
    value: PageTemplateValue
    label: str
    description: str
    # JSON Schema of the template's `content`, generated from the Pydantic
    # models the backend validates with, for the admin and Orion.
    content_schema: dict[str, Any]
