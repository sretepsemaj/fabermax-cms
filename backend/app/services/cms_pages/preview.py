"""A page as it would look with content not saved yet, for the editor's Preview.

The content goes through the same checks as a save (its template and
sections), and the page comes back as a read would return it; nothing is
written.
"""
from __future__ import annotations

from typing import Any

from app.cms.slot_layouts.current import with_current_layouts
from app.models import CmsPage
from app.schemas.cms_pages import CmsPageUpdate
from app.services.cms_pages._serializers import serialize_page_row
from app.services.cms_pages._templates import prepare_update_fields


def preview_admin_page(page: CmsPage, content: dict[str, Any]) -> dict[str, Any]:
    data = prepare_update_fields(
        CmsPageUpdate.model_validate({"content": content}),
        current_template=page.template,
        current_content=page.content_json,
    )
    return {**serialize_page_row(page), "content": with_current_layouts(data["content"])}

