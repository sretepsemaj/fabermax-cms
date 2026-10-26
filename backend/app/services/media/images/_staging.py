from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

from app.core.config import IMAGE_THUMB_WIDTH
from app.services.media.images._processing import save_webp

_TMP_SUFFIX = ".tmp"


@dataclass(frozen=True)
class StagedImage:
    """An image and thumbnail written to temporary files next to their final paths.

    Nothing visible changes until finalize(), so a failed save can discard the
    files without touching the image currently on the site.
    """

    file_path: Path
    thumb_path: Path

    @property
    def _tmp_file(self) -> Path:
        return self.file_path.with_name(self.file_path.name + _TMP_SUFFIX)

    @property
    def _tmp_thumb(self) -> Path:
        return self.thumb_path.with_name(self.thumb_path.name + _TMP_SUFFIX)

    def finalize(self) -> None:
        os.replace(self._tmp_file, self.file_path)
        os.replace(self._tmp_thumb, self.thumb_path)

    def discard(self) -> None:
        self._tmp_file.unlink(missing_ok=True)
        self._tmp_thumb.unlink(missing_ok=True)


def stage_webp_image(img: Image.Image, file_path: Path, thumb_path: Path) -> StagedImage:
    staged = StagedImage(file_path=file_path, thumb_path=thumb_path)
    try:
        save_webp(img, staged._tmp_file)
        save_webp(img, staged._tmp_thumb, max_w=IMAGE_THUMB_WIDTH)
    except Exception:
        staged.discard()
        raise
    return staged
