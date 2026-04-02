from __future__ import annotations

from typing import Any

from pydantic import BaseModel


class PhotoUploadResult(BaseModel):
    id: str
    file: str
    webp: str
    thumb: str
    meta: dict[str, Any] | list[Any] | str | int | float | bool | None = None

    @classmethod
    def from_upload(
        cls,
        *,
        image_id: str,
        file_base: str,
        webp_path: str,
        thumb_path: str,
        meta: dict[str, Any] | list[Any] | str | int | float | bool | None = None,
    ) -> "PhotoUploadResult":
        return cls(id=image_id, file=file_base, webp=webp_path, thumb=thumb_path, meta=meta)
