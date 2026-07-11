from __future__ import annotations

from pathlib import Path

from app.core.config import DATA_DIR, MEDIA_DIR, MEDIA_URL_PREFIX


ALLOWED_IMAGE_MEDIA_PURPOSES = {
    "logo",
    "home",
    "content",
    "contact",
    "library",
    "general",
}


def get_project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def get_data_dir() -> Path:
    return DATA_DIR


def get_media_root() -> Path:
    return MEDIA_DIR


def ensure_dir(path: Path) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    return path


def normalize_media_purpose(media_type: str, purpose: str | None) -> str:
    normalized_type = str(media_type or "").strip().lower()
    normalized_purpose = str(purpose or "general").strip().lower().replace("-", "_").replace(" ", "_")

    if normalized_type != "images":
        return "general"

    if normalized_purpose in ALLOWED_IMAGE_MEDIA_PURPOSES:
        return normalized_purpose

    return "general"


def get_media_dirs(media_type: str, purpose: str | None = None) -> tuple[Path, Path]:
    normalized_type = str(media_type or "").strip().lower() or "images"
    normalized_purpose = normalize_media_purpose(normalized_type, purpose)

    media_root = get_media_root()
    media_root = ensure_dir(media_root / normalized_type / normalized_purpose)
    webp_root = ensure_dir(media_root / "webp")
    thumb_root = ensure_dir(media_root / "thumbs")

    file_dir = ensure_dir(webp_root)
    thumb_dir = ensure_dir(thumb_root)

    return file_dir, thumb_dir


def get_image_media_storage_for_role(media_role: str | None) -> tuple[Path, Path, str]:
    prefix = MEDIA_URL_PREFIX.rstrip("/") or "/media"

    normalized_role = str(media_role or "").strip().lower()

    if normalized_role == "site_logo":
        file_dir, thumb_dir = get_media_dirs("images", "logo")
        return file_dir, thumb_dir, f"{prefix}/images/logo"

    if normalized_role == "home_image":
        file_dir, thumb_dir = get_media_dirs("images", "home")
        return file_dir, thumb_dir, f"{prefix}/images/home"

    if normalized_role == "content_image":
        file_dir, thumb_dir = get_media_dirs("images", "content")
        return file_dir, thumb_dir, f"{prefix}/images/content"

    if normalized_role == "contact_image":
        file_dir, thumb_dir = get_media_dirs("images", "contact")
        return file_dir, thumb_dir, f"{prefix}/images/contact"

    if normalized_role == "media_image":
        file_dir, thumb_dir = get_media_dirs("images", "library")
        return file_dir, thumb_dir, f"{prefix}/images/library"

    file_dir, thumb_dir = get_media_dirs("images", "general")
    return file_dir, thumb_dir, f"{prefix}/images/general"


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
