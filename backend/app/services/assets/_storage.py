from __future__ import annotations

from pathlib import Path

from app.core.config import DATA_DIR


def get_project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def get_data_dir() -> Path:
    return Path(DATA_DIR).resolve()


def get_media_root() -> Path:
    return get_data_dir() / "media"


def ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_asset_media_dirs(asset_type: str) -> tuple[Path, Path]:
    media_root = get_media_root()
    asset_root = ensure_dir(media_root / "assets" / asset_type)
    webp_root = ensure_dir(asset_root / "webp")
    thumb_root = ensure_dir(asset_root / "thumbs")

    file_dir = ensure_dir(webp_root)
    thumb_dir = ensure_dir(thumb_root)

    return file_dir, thumb_dir  