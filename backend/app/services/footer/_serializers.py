from __future__ import annotations

from typing import Any

from app.models.footer import FooterSettings
from app.schemas.footer import FooterRead
from app.services.footer._normalizers import normalize_footer_content


def serialize_footer(settings: FooterSettings) -> FooterRead:
    # The API field `content` is stored in the `content_json` column.
    data: dict[str, Any] = {
        name: getattr(settings, name) for name in FooterRead.model_fields if name != "content"
    }
    data["content"] = normalize_footer_content(settings.content_json)
    return FooterRead.model_validate(data)
