from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import require_admin
from app.cms.slot_layouts.builtin import builtin_layout_list
from app.schemas.api_response import ApiListData, ApiMeta, ApiResponse
from app.schemas.slot_layouts import SlotLayoutRead

router = APIRouter()


@router.get("", response_model=ApiResponse[ApiListData[SlotLayoutRead]], summary="The built-in section layouts", name="admin.slot_layouts:list")
def get_slot_layouts(_: None = Depends(require_admin)) -> ApiResponse[ApiListData[SlotLayoutRead]]:
    items = [SlotLayoutRead.model_validate(layout) for layout in builtin_layout_list()]
    return ApiResponse(
        ok=True,
        data=ApiListData(items=items),
        meta=ApiMeta(resource="admin.slot_layouts", action="list", count=len(items)),
        error=None,
    )
