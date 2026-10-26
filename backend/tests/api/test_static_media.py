from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app import main
from app.core import config
from app.services.sites.queries import get_default_site


@pytest.fixture
def original_site_file(db: Session, monkeypatch: pytest.MonkeyPatch) -> str:
    """A file in the original site's media folder; returns the site's public id."""
    site = get_default_site(db)  # the first site in a fresh database is site 1
    monkeypatch.setattr(main, "_original_site_public_id", None)  # cache from an earlier test
    path = config.MEDIA_DIR / "sites" / site.public_id / "images" / "library" / "webp" / "bowl.webp"
    path.parent.mkdir(parents=True)
    path.write_bytes(b"bowl-image")
    return f"{site.public_id}"


def test_new_media_url_is_served(client: TestClient, original_site_file: str) -> None:
    res = client.get(f"/media/sites/{original_site_file}/images/library/webp/bowl.webp")

    assert (res.status_code, res.content) == (200, b"bowl-image")


def test_old_media_url_serves_the_original_sites_file(client: TestClient, original_site_file: str) -> None:
    res = client.get("/media/images/library/webp/bowl.webp")

    assert (res.status_code, res.content) == (200, b"bowl-image")


def test_unknown_old_media_url_is_404(client: TestClient, original_site_file: str) -> None:
    res = client.get("/media/images/library/webp/missing.webp")

    assert res.status_code == 404


def test_old_media_url_cannot_escape_the_media_folder(client: TestClient, original_site_file: str) -> None:
    res = client.get("/media/images/../../../app.db")

    assert res.status_code == 404
