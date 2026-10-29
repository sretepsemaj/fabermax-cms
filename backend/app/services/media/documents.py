"""Documents a site links to, such as press articles in PDF, kept as plain files.

They live beside the site's images, under media/sites/<public id>/files/,
so they are served to the site's members like its images, and a site's
export copies every /media/ address its pages link to. They have no
database row: a page's link is the only thing that refers to one.
"""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.config import MEDIA_URL_PREFIX
from app.services.media._storage import SITES_DIR_NAME, ensure_dir, site_media_root
from app.services.sites.context import active_site
from app.utils.slug import slugify

FILES_DIR_NAME = "files"
# What each kind of document must start with, so a web page or an error
# message saved under a .pdf name is never kept as one.
DOCUMENT_TYPES: dict[str, bytes] = {
    "pdf": b"%PDF-",
}


class DocumentRefused(ValueError):
    """The file is not a document the site keeps."""


def store_document(db: Session, raw: bytes, *, name: str, extension: str) -> str:
    """Save a document for the active site under a name made from `name`; returns its address.

    The same name writes the same file, so importing a site again replaces
    its documents instead of adding copies.
    """
    extension = extension.lower().lstrip(".")
    signature = DOCUMENT_TYPES.get(extension)
    if signature is None:
        raise DocumentRefused(f"a .{extension} file is not a document the site keeps")
    if not raw.startswith(signature):
        raise DocumentRefused(f"the file is not a .{extension} document")
    public_id = active_site(db).public_id
    filename = f"{slugify(name, fallback='document')[:80].strip('-') or 'document'}.{extension}"
    folder = ensure_dir(site_media_root(public_id) / FILES_DIR_NAME)
    (folder / filename).write_bytes(raw)
    prefix = MEDIA_URL_PREFIX.rstrip("/") or "/media"
    return f"{prefix}/{SITES_DIR_NAME}/{public_id}/{FILES_DIR_NAME}/{filename}"
