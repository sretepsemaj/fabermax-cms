"""DES_SET_1 / DES_SET_2 legacy reads and isolated setup; DES-ONE-5: no page design choice."""
from copy import deepcopy

import pytest

from app.schemas.site_config import SiteConfigUpdate
from app.services.site_config._defaults import default_site_config
from app.services.site_config.commands import ensure_site_config_row, update_site_config
from app.services.site_config.queries import get_site_config
from app.services.sites.context import use_site
from app.services.sites.setup import create_new_site


@pytest.mark.parametrize("design", [None, "classic", "picture_first", "unknown", [], {}])
def test_DES_SET_1_DES_SET_2_legacy(db, design):
    # A value stored before DES-ONE-5 is never read and is dropped on the next settings save.
    row = ensure_site_config_row(db)
    row.identity_json = {"site_name": "Legacy", "page_design": design, "tagline": "  "}
    db.commit()
    before = deepcopy(row.identity_json)
    identity = get_site_config(db).identity
    assert "page_design" not in identity.model_dump()
    assert identity.tagline is None
    db.refresh(row)
    assert row.identity_json == before
    update_site_config(db, SiteConfigUpdate.model_validate({'seo_defaults': {'title': 'Saved separately'}}))
    db.refresh(row)
    assert row.identity_json == {k: v for k, v in before.items() if k != "page_design"}


def test_DES_SET_1_DES_SET_2_missing_stored_settings(db):
    row = ensure_site_config_row(db)
    row.identity_json = {"site_name": "Legacy"}
    db.commit()
    assert get_site_config(db).identity.tagline is None
    db.refresh(row)
    assert row.identity_json == {"site_name": "Legacy"}


def test_DES_SET_1_DES_SET_2_setup_merge(db, monkeypatch):
    defaults = default_site_config()
    defaults["identity"].update(tagline="Seeded")
    monkeypatch.setattr("app.services.site_config.commands.default_site_config", lambda: deepcopy(defaults))
    site = create_new_site(db, name="Named")
    with use_site(site.id):
        identity = get_site_config(db).identity
        assert identity.site_name == "Named"
        assert identity.tagline == "Seeded"


def test_DES_SET_1_DES_SET_2_setup_isolation(db):
    first = create_new_site(db, name="First")
    second = create_new_site(db, name="Second")
    with use_site(first.id):
        row = ensure_site_config_row(db)
        assert row.identity_json["site_name"] == "First"
        assert "page_design" not in row.identity_json
        assert row.identity_json["tagline"] is None
        row.identity_json = {**row.identity_json, "tagline": "First line"}
        db.commit()
    with use_site(second.id):
        identity = get_site_config(db).identity
        assert identity.site_name == "Second"
        assert identity.tagline is None
    with use_site(first.id):
        assert get_site_config(db).identity.tagline == "First line"
