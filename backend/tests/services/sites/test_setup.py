from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import SiteConfig
from app.services.sites.setup import create_new_site


def _theme(db: Session, name: str) -> dict:
    site = create_new_site(db, name=name)
    return db.execute(select(SiteConfig.theme_json).where(SiteConfig.site_id == site.id)).scalar_one()


def test_a_new_site_carries_its_own_name(db: Session) -> None:
    site = create_new_site(db, name="Joyce Robins")

    identity = db.execute(select(SiteConfig.identity_json).where(SiteConfig.site_id == site.id)).scalar_one()
    assert identity["site_name"] == "Joyce Robins"


def test_a_new_site_starts_neutral_with_one_blue_accent(db: Session) -> None:
    colors = _theme(db, "Joyce Robins")["colors"]

    assert (colors["page"]["bg"], colors["page"]["text"]) == ("#fafaf7", "#16181d")
    assert colors["button"]["bg"] == "#1e40af"


def test_a_new_site_uses_the_system_font(db: Session) -> None:
    fonts = _theme(db, "Joyce Robins")["fonts"]

    assert all(font.startswith("system-ui") for font in fonts.values())
