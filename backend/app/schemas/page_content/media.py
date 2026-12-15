"""Media template content. Mirrors frontend templates/media/schema/{types,content}.ts."""

from __future__ import annotations

import re
from typing import Any, Literal
from urllib.parse import urlsplit

from pydantic import ConfigDict, Field, field_validator, model_validator

from app.schemas.media_vocabulary import MediaRole

from ._common import SectionAction, StrictModel

# The media roles a media page can list come from the media domain's vocabulary.
MediaPageRole = MediaRole


class _MediaModel(StrictModel):
    # The media editor trims its inputs; the backend always has, so keep it.
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class MediaHeaderLink(_MediaModel):
    """Public collection navigation, separate from Classic's section actions."""

    label: str = Field(min_length=1)
    href: str = Field(min_length=1)

    @field_validator("href")
    @classmethod
    def safe_destination(cls, value: str) -> str:
        path = value == "/" or (re.fullmatch(r"/(?:[A-Za-z0-9_~.\-]+/)*[A-Za-z0-9_~.\-]+/?", value)
                                and all(part not in {".", ".."} for part in value.split("/")))
        external = False
        if re.fullmatch(r"https?://[^\s\\]+", value, re.IGNORECASE):
            try:
                url = urlsplit(value)
                external = bool(url.hostname) and not url.username and not url.password
                _ = url.port
            except ValueError:
                pass
        if not path and not external:
            raise ValueError("Link address must be a site path or http(s) URL")
        return value


class MediaPageHeader(_MediaModel):
    eyebrow: str = ""
    heading: str = "Gallery"
    intro: str = ""
    links: list[MediaHeaderLink] = Field(default_factory=list, exclude_if=lambda value: not value)


class MediaPageSource(_MediaModel):
    mode: Literal["all", "filtered"] = "filtered"
    media_role: MediaPageRole = "media_image"
    collection: str = ""


class MediaPageDisplay(_MediaModel):
    # "drawer": photos only, the name and details slide out of the photo pointed at.
    # "flow": each piece fills the screen in turn as people scroll, fading into the next.
    layout_variant: Literal["grid", "drawer", "flow"] = "grid"
    show_title: bool = True
    show_description: bool = False
    show_price: bool = True
    show_collection: bool = False
    show_materials: bool = False


class MediaPageLink(SectionAction):
    """A related-page link, in the same shape as a section action.

    Media pages stored before this model used `{label, url}`; that shape is
    still accepted on input and converted, so existing pages can be re-saved.
    """

    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    label: str = ""
    target_type: Literal["cms_page", "external_url"] = "external_url"
    href: str = ""

    @model_validator(mode="before")
    @classmethod
    def accept_legacy_url_shape(cls, value: Any) -> Any:
        if isinstance(value, dict) and "url" in value and "href" not in value and "target_type" not in value:
            legacy = dict(value)
            legacy["href"] = legacy.pop("url")
            legacy.setdefault("target_type", "external_url")
            legacy.setdefault("page_id", None)
            return legacy
        return value


class MediaPageContent(_MediaModel):
    # Absence means gallery, without changing Classic/old serialized shapes.
    opens_as: Literal["gallery", "grid"] | None = Field(default=None, exclude_if=lambda value: value is None)

    @field_validator("opens_as", mode="before")
    @classmethod
    def check_opens_as(cls, value: Any) -> Any:
        if value not in ("gallery", "grid"):
            raise ValueError("Opens as must be gallery or grid")
        return value

    show_page_header: bool = True
    page_header: MediaPageHeader = Field(default_factory=MediaPageHeader)
    source: MediaPageSource = Field(default_factory=MediaPageSource)
    display: MediaPageDisplay = Field(default_factory=MediaPageDisplay)
    links: list[MediaPageLink] = Field(default_factory=list)
