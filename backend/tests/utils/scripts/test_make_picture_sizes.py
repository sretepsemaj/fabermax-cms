from __future__ import annotations

import pytest
from PIL import Image
from sqlalchemy.orm import Session

from app.services.media._storage import site_media_root
from app.services.sites.queries import get_default_site
from app.utils.scripts import make_picture_sizes


@pytest.fixture
def older_picture(db: Session) -> str:
    """A picture saved before sizes existed; returns its site's slug."""
    site = get_default_site(db)
    main = site_media_root(site.public_id) / "images" / "library" / "webp" / "bowl.webp"
    main.parent.mkdir(parents=True)
    Image.new("RGB", (2000, 1000)).save(main, format="WEBP")
    return site.slug


def _sizes(db: Session) -> list[str]:
    folder = site_media_root(get_default_site(db).public_id) / "images" / "library" / "sizes"
    return sorted(path.name for path in folder.iterdir()) if folder.is_dir() else []


def test_without_apply_it_only_counts(db: Session, older_picture: str, capsys: pytest.CaptureFixture[str]) -> None:
    assert make_picture_sizes.main(["--site", older_picture]) == 0

    assert "1 pictures, 1 without all their sizes." in capsys.readouterr().out
    assert _sizes(db) == []


def test_apply_makes_the_missing_sizes(db: Session, older_picture: str) -> None:
    assert make_picture_sizes.main(["--site", older_picture, "--apply"]) == 0

    assert _sizes(db) == ["bowl-1280.webp", "bowl-640.webp"]


def test_an_unknown_site_is_refused(db: Session) -> None:
    assert make_picture_sizes.main(["--site", "nobody"]) == 1
