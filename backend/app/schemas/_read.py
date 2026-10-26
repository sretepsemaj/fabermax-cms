from __future__ import annotations

import logging
import typing
from typing import Any, ClassVar

from pydantic import BaseModel, model_validator
from pydantic_core import PydanticUndefined

logger = logging.getLogger(__name__)


class StoredChoicesFallback(BaseModel):
    """Read schemas: a stored value outside a field's fixed choices never fails a read.

    Request schemas reject unknown choices. A row written before a choice list
    was tightened, or edited by hand, could still hold one; returning a 500 for
    it would break whole admin and public pages. Such a value is replaced in the
    response by READ_FALLBACKS[field], else the field default, and logged so the
    row can be fixed. The database is left untouched.
    """

    READ_FALLBACKS: ClassVar[dict[str, Any]] = {}

    @model_validator(mode="before")
    @classmethod
    def _fall_back_on_unknown_choices(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            # Validating straight from an ORM row (from_attributes=True).
            data = {name: getattr(data, name) for name in cls.model_fields if hasattr(data, name)}
        else:
            data = dict(data)

        for name, field in cls.model_fields.items():
            choices = _literal_choices(field.annotation)
            if not choices or name not in data or data[name] in choices:
                continue
            fallback = cls.READ_FALLBACKS.get(name, field.default)
            if fallback is PydanticUndefined:
                continue
            logger.warning(
                "%s.%s holds %r, which is not one of its choices; returning %r",
                cls.__name__,
                name,
                data[name],
                fallback,
            )
            data[name] = fallback
        return data


def _literal_choices(annotation: Any) -> set[Any]:
    if typing.get_origin(annotation) is typing.Literal:
        return set(typing.get_args(annotation))
    choices: set[Any] = set()
    for arg in typing.get_args(annotation):
        choices |= _literal_choices(arg)
    return choices
