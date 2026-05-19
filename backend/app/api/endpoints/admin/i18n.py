from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db import get_db
from app.schemas.api_response import ApiMeta, ApiResponse
from app.services.i18n import load_i18n_messages
from app.services.site_profile.queries import get_site_profile

router = APIRouter()


class I18nMessagesData(BaseModel):
    locale: str
    fallback_locale: str
    namespaces: list[str] = Field(default_factory=list)
    messages: dict[str, str] = Field(default_factory=dict)


def _parse_namespaces(value: str) -> list[str]:
    namespaces: list[str] = []
    seen = set()

    for item in str(value or "").split(","):
        namespace = item.strip()
        if not namespace or namespace in seen:
            continue
        namespaces.append(namespace)
        seen.add(namespace)

    return namespaces


@router.get("", response_model=ApiResponse[I18nMessagesData])
def get_admin_i18n_messages(
	namespaces: Annotated[str, Query(description="Comma-separated i18n namespaces")],
	locale: Annotated[str | None, Query(description="Optional locale override")] = None,
	db: Session = Depends(get_db),
) -> ApiResponse[I18nMessagesData]:
    profile = get_site_profile(db)
    localization = profile.localization
    requested_locale = str(locale or localization.admin_locale or "").strip().lower()
    fallback_locale = str(localization.fallback_locale or "en").strip().lower() or "en"
    enabled_locales = {str(item).strip().lower() for item in localization.enabled_locales}

    active_locale = requested_locale or fallback_locale
    if enabled_locales and active_locale not in enabled_locales:
        active_locale = fallback_locale

    namespace_list = _parse_namespaces(namespaces)
    messages = load_i18n_messages(
        locale=active_locale,
        fallback_locale=fallback_locale,
        namespaces=namespace_list,
    )

    return ApiResponse(
        ok=True,
        data=I18nMessagesData(
            locale=active_locale,
            fallback_locale=fallback_locale,
            namespaces=namespace_list,
            messages=messages,
        ),
        meta=ApiMeta(resource="admin.i18n", action="get"),
        error=None,
    )
