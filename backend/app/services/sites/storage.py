from __future__ import annotations

import hashlib
import shutil
from dataclasses import dataclass, field
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import SitePublishTarget
from app.services.export.connection import legacy_deploy_key_path, site_deploy_key_path
from app.services.media._storage import get_media_root, site_media_root
from app.services.sites.queries import original_site_public_id

# Cleanup after Phase 4b moved media and deploy keys into per-site folders.
# Both operations only report unless apply=True.

DEPLOY_KEY_FILES = ("id_ed25519", "id_ed25519.pub", "known_hosts")


@dataclass
class StorageReport:
    done: list[str] = field(default_factory=list)
    kept: list[str] = field(default_factory=list)


def move_legacy_deploy_keys(db: Session, *, apply: bool) -> StorageReport:
    """Move each site's per-repository deploy key into its per-site folder."""
    report = StorageReport()
    for target in db.execute(select(SitePublishTarget)).scalars():
        legacy_dir = legacy_deploy_key_path(target).parent
        site_dir = site_deploy_key_path(target).parent
        if not legacy_deploy_key_path(target).is_file():
            continue
        if site_deploy_key_path(target).exists():
            report.kept.append(f"{legacy_dir}: site {target.site.slug} already has a key in {site_dir}")
            continue
        report.done.append(f"{legacy_dir} -> {site_dir}")
        if apply:
            site_dir.mkdir(parents=True, mode=0o700, exist_ok=True)
            site_dir.chmod(0o700)
            for name in DEPLOY_KEY_FILES:
                if (legacy_dir / name).exists():
                    shutil.move(legacy_dir / name, site_dir / name)
            if not any(legacy_dir.iterdir()):
                legacy_dir.rmdir()
    return report


def remove_legacy_media(db: Session, *, apply: bool) -> StorageReport:
    """Delete old <media>/images files that have an identical copy in the original site's folder."""
    report = StorageReport()
    public_id = original_site_public_id(db)
    legacy_root = get_media_root() / "images"
    if public_id is None or not legacy_root.is_dir():
        return report

    site_root = site_media_root(public_id) / "images"
    for legacy_file in sorted(p for p in legacy_root.rglob("*") if p.is_file()):
        copy = site_root / legacy_file.relative_to(legacy_root)
        if copy.is_file() and _sha256(copy) == _sha256(legacy_file):
            report.done.append(str(legacy_file))
            if apply:
                legacy_file.unlink()
        else:
            report.kept.append(f"{legacy_file}: no identical copy in {site_root}")
    if apply:
        for directory in sorted((p for p in legacy_root.rglob("*") if p.is_dir()), reverse=True):
            if not any(directory.iterdir()):
                directory.rmdir()
        if not any(legacy_root.iterdir()):
            legacy_root.rmdir()
    return report


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()
