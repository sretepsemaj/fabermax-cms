from __future__ import annotations

import io

import pytest
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy.orm import Session

from app import main
from app.core import config
from app.models import Site
from app.services.sites.commands import create_site
from app.services.sites.demo_link import DEMO_COOKIE, create_demo_invite
from app.services.sites.queries import get_default_site
from tests.support.helpers.sites import add_site_user, logged_in_client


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


def test_old_media_url_is_404_once_the_original_site_is_deleted(
    client: TestClient, db: Session, original_site_file: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    site = db.query(Site).filter(Site.public_id == original_site_file).one()
    db.delete(site)
    db.commit()
    monkeypatch.setattr(main, "_original_site_public_id", None)

    assert client.get("/media/images/library/webp/bowl.webp").status_code == 404


def test_old_media_url_cannot_escape_the_media_folder(client: TestClient, original_site_file: str) -> None:
    res = client.get("/media/images/../../../app.db")

    assert res.status_code == 404


# Who may load a site's files


@pytest.fixture
def customer_file(db: Session) -> str:
    """A file of a site that is not the default site; returns its URL."""
    get_default_site(db)  # the landing site, created first
    site = create_site(db, name="Wendy Foster Creative")
    add_site_user(db, "wendy@example.com", site=site)
    path = config.MEDIA_DIR / "sites" / site.public_id / "images" / "library" / "webp" / "vase.webp"
    path.parent.mkdir(parents=True)
    path.write_bytes(b"vase-image")
    return f"/media/sites/{site.public_id}/images/library/webp/vase.webp"


def test_default_site_files_are_open_to_everyone(client: TestClient, original_site_file: str) -> None:
    res = client.get(f"/media/sites/{original_site_file}/images/library/webp/bowl.webp")

    assert res.status_code == 200
    assert res.headers["cache-control"] == "private, no-cache"


def test_another_sites_files_are_not_found_for_a_visitor(client: TestClient, customer_file: str) -> None:
    assert client.get(customer_file).status_code == 404


def test_a_member_loads_their_sites_files(customer_file: str) -> None:
    res = logged_in_client("wendy@example.com").get(customer_file)

    assert (res.status_code, res.content) == (200, b"vase-image")


def test_a_member_of_another_site_gets_not_found(db: Session, customer_file: str) -> None:
    other = create_site(db, name="Someone Else")
    add_site_user(db, "someone@example.com", site=other)

    assert logged_in_client("someone@example.com").get(customer_file).status_code == 404


def test_an_operator_loads_every_sites_files(db: Session, customer_file: str) -> None:
    add_site_user(db, "operator@example.com", operator=True)

    assert logged_in_client("operator@example.com").get(customer_file).status_code == 200


def _demo_token(db: Session) -> str:
    site = db.query(Site).filter(Site.name == "Wendy Foster Creative").one()
    site.stage = "demo"
    db.commit()
    operator = add_site_user(db, "ops@fabermax.com", operator=True)
    return create_demo_invite(db, operator, site.slug, "owner@example.com").token


def test_a_demo_link_loads_its_sites_files(client: TestClient, db: Session, customer_file: str) -> None:
    client.cookies.set(DEMO_COOKIE, _demo_token(db))

    assert (client.get(customer_file).status_code, client.get(customer_file).content) == (200, b"vase-image")


def test_a_made_up_demo_link_gets_not_found(client: TestClient, db: Session, customer_file: str) -> None:
    _demo_token(db)
    client.cookies.set(DEMO_COOKIE, "made-up")

    assert client.get(customer_file).status_code == 404


def test_files_outside_a_sites_folder_are_not_served(client: TestClient, original_site_file: str) -> None:
    stray = config.MEDIA_DIR / "stray.txt"
    stray.write_bytes(b"stray")

    assert client.get("/media/stray.txt").status_code == 404
    assert client.get("/media/sites/../stray.txt").status_code == 404


# A picture's smaller sizes


def test_a_missing_size_is_made_on_first_request(client: TestClient, db: Session) -> None:
    site = get_default_site(db)
    folder = config.MEDIA_DIR / "sites" / site.public_id / "images" / "library"
    (folder / "webp").mkdir(parents=True)
    Image.new("RGB", (2000, 1000)).save(folder / "webp" / "bowl.webp", format="WEBP")

    res = client.get(f"/media/sites/{site.public_id}/images/library/sizes/bowl-640.webp")

    assert res.status_code == 200
    with Image.open(io.BytesIO(res.content)) as img:
        assert img.size == (640, 320)


def test_a_size_of_a_missing_picture_is_404(client: TestClient, db: Session) -> None:
    site = get_default_site(db)

    res = client.get(f"/media/sites/{site.public_id}/images/library/sizes/gone-640.webp")

    assert res.status_code == 404


def test_another_sites_sizes_are_not_made_for_a_visitor(client: TestClient, customer_file: str) -> None:
    size_url = customer_file.replace("/webp/vase.webp", "/sizes/vase-640.webp")

    assert client.get(size_url).status_code == 404
    assert not (config.MEDIA_DIR / size_url.removeprefix("/media/")).exists()
