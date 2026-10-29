from __future__ import annotations

import pytest
from sqlalchemy.orm import Session

from app.core import config
from app.services.media.documents import DocumentRefused, store_document
from app.services.sites.context import use_site
from app.services.sites.setup import create_new_site

PDF = b"%PDF-1.4\n%press article\n"


def test_store_document_keeps_the_file_in_the_sites_files_folder(db: Session) -> None:
    site = create_new_site(db, name="Studio Example")
    with use_site(site.id):
        address = store_document(db, PDF, name="Southwest Art, July 2008", extension="PDF")

    assert address == f"/media/sites/{site.public_id}/files/southwest-art-july-2008.pdf"
    assert (config.MEDIA_DIR / address.removeprefix("/media/")).read_bytes() == PDF


def test_store_document_refuses_a_page_saved_under_a_pdf_name(db: Session) -> None:
    site = create_new_site(db, name="Studio Example")
    with use_site(site.id), pytest.raises(DocumentRefused):
        store_document(db, b"<!doctype html><p>Not found</p>", name="article", extension="pdf")


def test_store_document_refuses_kinds_of_file_it_does_not_keep(db: Session) -> None:
    site = create_new_site(db, name="Studio Example")
    with use_site(site.id), pytest.raises(DocumentRefused):
        store_document(db, b"MZ", name="setup", extension="exe")
