"""A page as it would look with content not saved yet, for the editor's Preview.

The content goes through the same checks as a save (its template, the
layout rules), and the page comes back as a read would return it; nothing is
written.
"""
from __future__ import annotations

from typing import Any

from app.cms.slot_layouts.current import with_current_layouts
from app.models import CmsPage
from app.schemas.cms_pages import CmsPageUpdate
from app.services.cms_pages._layouts import check_layout_changes
from app.services.cms_pages._serializers import serialize_page_row
from app.services.cms_pages._templates import prepare_update_fields


def preview_admin_page(page: CmsPage, content: dict[str, Any], *, may_edit_layouts: bool) -> dict[str, Any]:
    data = prepare_update_fields(
        CmsPageUpdate.model_validate({"content": content}),
        current_template=page.template,
        current_content=page.content_json,
    )
    check_layout_changes(page.content_json, data["content"], may_edit_layouts=may_edit_layouts)
    return {**serialize_page_row(page), "content": with_current_layouts(data["content"])}

