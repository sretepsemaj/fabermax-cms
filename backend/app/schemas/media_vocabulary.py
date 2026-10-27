from __future__ import annotations

from typing import Literal

# Controlled vocabularies of the media domain. The database stores them as
# plain strings; the API accepts and returns only these values.

MediaType = Literal["image"]

MediaRole = Literal[
    "home_image",
    "content_image",
    "contact_image",
    "media_image",
    "site_logo",
]

MediaStatus = Literal["draft", "published", "archived"]

MediaDetailDisplayPreset = Literal["vertical", "horizontal", "square"]

MediaPublicSort = Literal["sort_order", "newest", "title"]
