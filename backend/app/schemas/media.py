from __future__ import annotations

from datetime import datetime
from typing import Annotated, Any, ClassVar

from fastapi import UploadFile
from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints

from app.schemas._read import StoredChoicesFallback
from app.schemas.media_vocabulary import (
    MediaDetailDisplayPreset,
    MediaRole,
    MediaStatus,
    MediaType,
)
from app.utils.slug import slugify


class MediaPublicRead(StoredChoicesFallback):
    """A media item as the public site sees it: published and not deleted."""

    READ_FALLBACKS: ClassVar[dict[str, Any]] = {"media_type": "image", "media_role": "media_image", "detail_display_preset": "square"}

    id: int
    file_key: str

    media_type: MediaType
    media_role: MediaRole
    is_featured: bool

    file_path: str
    thumb_path: str | None
    mime_type: str | None
    file_size: int | None
    width: int | None
    height: int | None

    title: str
    description: str
    alt_text: str
    # Free display text such as "$120" or "on request"; never parsed as a number.
    price: str | None
    size: str | None
    detail_display_preset: MediaDetailDisplayPreset

    collection: str | None
    category: str | None
    slug: str
    sort_order: int

    tags: list[str]
    materials: list[str]

    created_at: datetime
    updated_at: datetime


class MediaRead(MediaPublicRead):
    """A media item as the admin sees it, with its editorial and deletion state."""

    # An unknown stored status reads as draft, so it is never shown publicly by mistake.
    READ_FALLBACKS: ClassVar[dict[str, Any]] = {**MediaPublicRead.READ_FALLBACKS, "status": "draft"}

    status: MediaStatus
    is_deleted: bool
    deleted_at: datetime | None


class MediaLabelRead(BaseModel):
    value: str
    label: str
    count: int
    collection: str | None = None


class MediaLabelsRead(BaseModel):
    roles: list[MediaLabelRead] = Field(default_factory=list)
    collections: list[MediaLabelRead] = Field(default_factory=list)
    categories: list[MediaLabelRead] = Field(default_factory=list)


# --- Requests ---------------------------------------------------------------
# Media writes are multipart forms (they carry the image file). An empty form
# value is an explicit value: it clears a nullable field and empties a text
# field. A field left out keeps its stored value.


def _empty_to_none(value: str | None) -> str | None:
    return value or None


def _slug_or_none(value: str | None) -> str | None:
    if not value:
        return None
    slug = slugify(value, fallback="")
    if not slug:
        raise ValueError("must contain at least one letter or digit")
    return slug


# Optional free text; empty means none.
OptionalText = Annotated[str | None, AfterValidator(_empty_to_none)]
SizeText = Annotated[str, StringConstraints(strip_whitespace=False, max_length=64)]
OptionalSize = Annotated[SizeText | None, AfterValidator(_empty_to_none)]
# Collection or category, stored as a URL slug; empty means none.
OptionalSlug = Annotated[str | None, AfterValidator(_slug_or_none)]
# Comma-separated list, such as "oil, canvas"; empty means an empty list.
CsvText = Annotated[str, Field(description="Comma-separated values")]

MEDIA_REQUEST_CONFIG = ConfigDict(extra="forbid", str_strip_whitespace=True)


class MediaUploadFields(BaseModel):
    """What a new image carries besides its file: the upload form's fields,
    also filled in by imports that bring images from another site."""

    model_config = MEDIA_REQUEST_CONFIG

    media_type: MediaType = "image"
    media_role: MediaRole = "media_image"
    status: MediaStatus = "draft"
    is_featured: bool = False

    title: str = ""
    description: str = ""
    alt_text: str = ""
    # Free display text such as "$120" or "on request"; never parsed as a number.
    price: OptionalText = None
    size: OptionalSize = None
    detail_display_preset: MediaDetailDisplayPreset = "square"

    collection: OptionalSlug = None
    category: OptionalSlug = None
    sort_order: int = 0
    tags: CsvText = ""
    materials: CsvText = ""


class MediaUploadRequest(MediaUploadFields):
    """Form fields of POST /admin/v1/media/upload."""

    file: UploadFile


class MediaUpdate(BaseModel):
    """Form fields of POST /admin/v1/media/{file_key}/save; every field is optional."""

    model_config = MEDIA_REQUEST_CONFIG

    file: UploadFile | None = None
    media_role: MediaRole | None = None
    status: MediaStatus | None = None
    is_featured: bool | None = None

    title: str | None = None
    description: str | None = None
    alt_text: str | None = None
    # Free display text such as "$120" or "on request"; never parsed as a number.
    price: OptionalText = None
    size: OptionalSize = None
    detail_display_preset: MediaDetailDisplayPreset | None = None

    collection: OptionalSlug = None
    category: OptionalSlug = None
    sort_order: int | None = None
    tags: CsvText | None = None
    materials: CsvText | None = None
