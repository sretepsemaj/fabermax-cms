from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import bind_site_for_member, require_admin
from app.db import get_db
from app.schemas.api_response import ApiMeta, ApiResponse
from app.schemas.i18n import AdminLanguageUpdate, I18nMessagesRead
from app.schemas.site_profile import SiteProfileRead
from app.services.i18n.commands import update_admin_language
from app.services.i18n.queries import get_admin_i18n_message_data

router = APIRouter()


@router.get("", response_model=ApiResponse[I18nMessagesRead], name="admin.i18n:get")
def get_admin_i18n_messages(
	namespaces: Annotated[str, Query(description="Comma-separated i18n namespaces")],
	locale: Annotated[str | None, Query(description="Optional locale override")] = None,
	# The login page loads these before sign-in, on the default site's language.
	_: object = Depends(bind_site_for_member),
	db: Session = Depends(get_db),
) -> ApiResponse[I18nMessagesRead]:
    data = get_admin_i18n_message_data(db, namespaces=namespaces, locale=locale)

    return ApiResponse(
        ok=True,
        data=data,
        meta=ApiMeta(resource="admin.i18n", action="get"),
        error=None,
    )


@router.post("/language", response_model=ApiResponse[SiteProfileRead], name="admin.i18n:update")
def post_admin_i18n_language(
    payload: AdminLanguageUpdate,
    _: None = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ApiResponse[SiteProfileRead]:
    profile = update_admin_language(db, payload)

    return ApiResponse(
        ok=True,
        data=profile,
        meta=ApiMeta(resource="admin.i18n", action="update"),
        error=None,
    )
