from __future__ import annotations

from pathlib import Path
import os


def get_project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def get_data_dir() -> Path:
    return Path(os.getenv("DATA_DIR", get_project_root() / "data")).resolve()


def get_media_root() -> Path:
    return get_data_dir() / "media"


def ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_photos_media_dirs() -> tuple[Path, Path]:
    media_root = get_media_root()
    webp_dir = ensure_dir(media_root / "webp")
    thumb_dir = ensure_dir(media_root / "thumb")
    return webp_dir, thumb_dir


def get_content_media_dirs() -> tuple[Path, Path]:
    content_root = get_media_root() / "content"
    webp_dir = ensure_dir(content_root / "webp")
    thumb_dir = ensure_dir(content_root / "thumb")
    return webp_dir, thumb_dir


def get_about_portraits_dir() -> Path:
    return ensure_dir(get_media_root() / "about" / "portraits")
