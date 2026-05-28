from __future__ import annotations

from pathlib import Path

from app.core.config import DATA_DIR, MEDIA_DIR, MEDIA_URL_PREFIX


def get_project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def get_data_dir() -> Path:
    return DATA_DIR


def get_media_root() -> Path:
    return MEDIA_DIR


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


def media_url_to_path(media_url: str | None) -> Path | None:
    if not media_url:
        return None

    prefix = MEDIA_URL_PREFIX.rstrip("/") or "/media"
    value = str(media_url).strip()
    if not value.startswith(f"{prefix}/"):
        return None

    media_root = MEDIA_DIR.resolve()
    relative = value[len(prefix) :].lstrip("/")
    path = (media_root / relative).resolve()

    try:
        path.relative_to(media_root)
    except ValueError:
        return None

    return path


def delete_media_file(media_url: str | None) -> bool:
    path = media_url_to_path(media_url)
    if path is None or not path.exists() or not path.is_file():
        return False

    path.unlink()
    return True
