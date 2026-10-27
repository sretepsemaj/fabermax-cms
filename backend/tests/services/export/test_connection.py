from __future__ import annotations

from pathlib import Path

import pytest
from sqlalchemy.orm import Session

from app.models import SitePublishTarget
from app.services.export.connection import (
    deploy_private_key_path,
    ensure_deploy_key,
    legacy_deploy_key_path,
    site_deploy_key_path,
)
from app.services.sites.commands import create_site


@pytest.fixture
def target(db: Session, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> SitePublishTarget:
    monkeypatch.setenv("FABERMAX_DEPLOY_KEY_ROOT", str(tmp_path / "keys"))
    site = create_site(db, name="Wendy Foster Creative")
    row = SitePublishTarget(site_id=site.id, owner="wendy", repo="wendy-site", remote_url="git@github.com:wendy/wendy-site.git")
    db.add(row)
    db.commit()
    return row


def _write_key(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("private")
    path.with_suffix(".pub").write_text("ssh-ed25519 AAAA test")


def test_new_sites_use_a_per_site_key_path(target: SitePublishTarget, tmp_path: Path) -> None:
    assert deploy_private_key_path(target) == tmp_path / "keys" / "sites" / target.site.public_id / "id_ed25519"


def test_an_old_per_repository_key_keeps_working_until_moved(target: SitePublishTarget, tmp_path: Path) -> None:
    _write_key(legacy_deploy_key_path(target))

    assert deploy_private_key_path(target) == tmp_path / "keys" / "wendy-site" / "id_ed25519"


def test_a_per_site_key_wins_over_an_old_one(target: SitePublishTarget) -> None:
    _write_key(legacy_deploy_key_path(target))
    _write_key(site_deploy_key_path(target))

    assert deploy_private_key_path(target) == site_deploy_key_path(target)


def test_a_new_key_is_created_in_the_sites_folder(target: SitePublishTarget) -> None:
    connection = ensure_deploy_key(target)

    assert connection.deploy_key.configured is True
    assert site_deploy_key_path(target).is_file()
    assert site_deploy_key_path(target).stat().st_mode & 0o777 == 0o600
