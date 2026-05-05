from __future__ import annotations

from typing import Any

from app.schemas.cms_pages import CmsPageUpdate


def payload_to_update_dict(payload: CmsPageUpdate) -> dict[str, Any]:
    if hasattr(payload, "model_dump"):
        return payload.model_dump(exclude_unset=True)

    return payload.dict(exclude_unset=True)