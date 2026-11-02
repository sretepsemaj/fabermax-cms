# backend/app/schemas/api_response.py

from __future__ import annotations

from typing import Any, Generic, Literal, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


def empty_items() -> list[Any]:
    return []

ApiResource = Literal[
    # Requests that match no route, such as an unknown URL.
    "api",
    "public.pages",
    "public.media",
    "public.site_config",
    "public.site_profile",
    "public.header_nav",
    "public.footer",
    "admin.pages",
    "admin.media",
    "admin.site_config",
    "admin.site_profile",
    "admin.i18n",
    "admin.header_nav",
    "admin.footer",
    "admin.export",
    "admin.custom_domain",
    "admin.menu",
    "admin.slot_layouts",
    "admin.orion.site_profile",
    "admin.orion.admin_home",
    "admin.orion.site_config",
    "admin.orion.pages.contact",
    "admin.orion.section_builder",
    "admin.orion.interpreter",
    "admin.orion.help",
    "admin.page_templates",
    "admin.auth",
    "admin.sites",
]

ApiAction = Literal[
    "list",
    "get",
    "create",
    "update",
    "delete",
    "apply",
    "login",
    "logout",
    "signup",
    "propose",
    "summarize",
    "context",
    "decide",
    "intent",
    "status",
    "preflight",
    "build",
    "ask",
    "preview",
    "publish",
]


class ApiErrorDetail(BaseModel):
    """One invalid input field: where it is, what is wrong, and the error type."""

    loc: list[str | int]
    msg: str
    type: str


class ApiError(BaseModel):
    code: str
    message: str
    details: list[ApiErrorDetail] | None = None


class ApiMeta(BaseModel):
    resource: ApiResource
    action: ApiAction
    count: int | None = None


class ApiResponse(BaseModel, Generic[T]):
    ok: bool
    data: T | None
    meta: ApiMeta
    error: ApiError | None = None


class ApiListData(BaseModel, Generic[T]):
    items: list[T] = Field(default_factory=empty_items)


class DeleteData(BaseModel):
    deleted: bool = True
    id: int


class PageData(BaseModel, Generic[T]):
    page: T


class TemplateData(BaseModel, Generic[T]):
    template: T


class MediaData(BaseModel, Generic[T]):
    media: T


class MediaDeleteData(BaseModel, Generic[T]):
    deleted: bool = True
    soft_deleted: bool = True
    file_key: str
    media: T | None = None
