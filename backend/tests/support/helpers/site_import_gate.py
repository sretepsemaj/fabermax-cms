"""Disposable, offline Picture First gate setup and exact preservation snapshots."""
from __future__ import annotations

from copy import deepcopy

from sqlalchemy import select

from app.core import config
from app.models import CmsPage, Media, SiteConfig, SiteRedirect
from app.services.site_config.commands import ensure_site_config_row
from app.services.sites.commands import create_site
from app.services.sites.context import use_site
from app.utils.scripts import import_squarespace as cli
from tests.support.helpers.site_import import BASE
from tests.support.helpers.site_import_picture_first import (
    PictureFirstFetcher,
    picture_first_source,
    save_picture_first_source,
)
from tests.support.helpers.site_import_saved import snapshot


def gate_setup(db, tmp_path, monkeypatch, source):
    bodies, assets, _ = picture_first_source()
    fetchers = []

    def fetcher(*args, **kwargs):
        result = PictureFirstFetcher(overrides=bodies)
        fetchers.append(result)
        return result

    monkeypatch.setattr(cli, "HttpFetcher", fetcher)
    site = create_site(db, name="Synthetic gate studio")
    with use_site(site.id):
        cfg = ensure_site_config_row(db)
        cfg.identity_json = {**cfg.identity_json, "page_design": "picture_first"}
        db.commit()
    args = ["--site", site.slug, "--contact-email", "owner@studio.example"]
    if source == "saved":
        save_picture_first_source(tmp_path / "source", bodies, assets)
        args += ["--saved", str(tmp_path / "source")]
    else:
        args += ["--from", BASE]
    runs = []

    def workspace(*args):
        path = tmp_path / f"run-{len(runs)}"
        path.mkdir()
        runs.append(path)
        return path

    monkeypatch.setattr(cli, "import_workspace", workspace)
    return site, args, runs, fetchers


def exact_state(db, site):
    db.expire_all()
    rows = {}
    for model in (CmsPage, Media, SiteRedirect, SiteConfig):
        rows[model.__name__] = [
            {c.name: getattr(row, c.name) for c in model.__table__.columns}
            for row in db.scalars(select(model).where(model.site_id == site.id).order_by(model.id))]
    return deepcopy((rows, snapshot(config.MEDIA_DIR)))
