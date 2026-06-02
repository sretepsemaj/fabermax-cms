# backend/app/schemas/api_response.py

from __future__ import annotations

from typing import Any, Generic, Literal, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


def empty_items() -> list[Any]:
    return []

ApiResource = Literal[
    "public.pages",
    "public.assets",
    "public.site",
    "public.site_config",
    "public.site_profile",
    "public.header_nav",
    "public.footer",
    "admin.pages",
    "admin.assets",
    "admin.site",
    "admin.site_config",
    "admin.site_profile",
    "admin.i18n",
    "admin.header_nav",
    "admin.footer",
    "admin.orion.site_profile",
    "admin.orion.admin_home",
    "admin.orion.site",
    "admin.orion.pages.contact",
    "admin.page_templates",
    "admin.auth",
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
    "propose",
    "summarize",
    "capabilities",
    "context",
    "decide",
    "intent",
]


class ApiError(BaseModel):
    code: str
    message: str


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


class AdminPageData(BaseModel, Generic[T]):
    page: T


class DeleteData(BaseModel):
    deleted: bool = True
    id: int


class PageData(BaseModel, Generic[T]):
    page: T


class TemplateData(BaseModel, Generic[T]):
    template: T


class AssetData(BaseModel, Generic[T]):
    asset: T


class AssetDeleteData(BaseModel, Generic[T]):
    deleted: bool = True
    soft_deleted: bool = True
    file_key: str
    asset: T | None = None
