from __future__ import annotations

from pathlib import Path

import pytest
from sqlalchemy.orm import Session

from app.core import config
from app.models import SitePublishTarget
from app.services.export.connection import legacy_deploy_key_path, site_deploy_key_path
from app.services.sites.queries import get_default_site
from app.services.sites.storage import move_legacy_deploy_keys, remove_legacy_media


@pytest.fixture
def target(db: Session, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> SitePublishTarget:
    monkeypatch.setenv("FABERMAX_DEPLOY_KEY_ROOT", str(tmp_path / "keys"))
    site = get_default_site(db)  # site 1 in a fresh database
    row = SitePublishTarget(site_id=site.id, owner="wendy", repo="wendy-site", remote_url="git@github.com:wendy/wendy-site.git")
    db.add(row)
    db.commit()
    legacy = legacy_deploy_key_path(row)
    legacy.parent.mkdir(parents=True)
    for name, content in [("id_ed25519", "private"), ("id_ed25519.pub", "public"), ("known_hosts", "hosts")]:
        (legacy.parent / name).write_text(content)
    return row


def test_key_move_only_reports_without_apply(db: Session, target: SitePublishTarget) -> None:
    report = move_legacy_deploy_keys(db, apply=False)

    assert len(report.done) == 1
    assert legacy_deploy_key_path(target).is_file()
    assert not site_deploy_key_path(target).exists()


def test_key_move_moves_every_key_file_with_private_permissions(db: Session, target: SitePublishTarget) -> None:
    move_legacy_deploy_keys(db, apply=True)

    site_dir = site_deploy_key_path(target).parent
    assert sorted(p.name for p in site_dir.iterdir()) == ["id_ed25519", "id_ed25519.pub", "known_hosts"]
    assert (site_dir / "id_ed25519").read_text() == "private"
    assert site_dir.stat().st_mode & 0o777 == 0o700
    assert not legacy_deploy_key_path(target).parent.exists()


def test_key_move_never_overwrites_a_site_key(db: Session, target: SitePublishTarget) -> None:
    site_key = site_deploy_key_path(target)
    site_key.parent.mkdir(parents=True)
    site_key.write_text("newer")

    report = move_legacy_deploy_keys(db, apply=True)

    assert report.done == [] and len(report.kept) == 1
    assert site_key.read_text() == "newer"
    assert legacy_deploy_key_path(target).is_file()


def _media_pair(db: Session, relative: str, *, legacy: bytes, copy: bytes | None) -> tuple[Path, Path]:
    site = get_default_site(db)
    old = config.MEDIA_DIR / "images" / relative
    new = config.MEDIA_DIR / "sites" / site.public_id / "images" / relative
    old.parent.mkdir(parents=True, exist_ok=True)
    old.write_bytes(legacy)
    if copy is not None:
        new.parent.mkdir(parents=True, exist_ok=True)
        new.write_bytes(copy)
    return old, new


def test_media_cleanup_deletes_only_files_with_an_identical_copy(db: Session) -> None:
    same_old, same_new = _media_pair(db, "library/webp/same.webp", legacy=b"a", copy=b"a")
    changed_old, _ = _media_pair(db, "library/webp/changed.webp", legacy=b"old", copy=b"new")
    lonely_old, _ = _media_pair(db, "content/webp/lonely.webp", legacy=b"only-here", copy=None)

    report = remove_legacy_media(db, apply=True)

    assert not same_old.exists() and same_new.read_bytes() == b"a"
    assert changed_old.read_bytes() == b"old"
    assert lonely_old.read_bytes() == b"only-here"
    assert len(report.done) == 1 and len(report.kept) == 2


def test_media_cleanup_only_reports_without_apply(db: Session) -> None:
    old, _ = _media_pair(db, "library/webp/same.webp", legacy=b"a", copy=b"a")

    report = remove_legacy_media(db, apply=False)

    assert report.done == [str(old)]
    assert old.is_file()
