from __future__ import annotations

from sqlalchemy.orm import Session

from app.models import CmsPage, Media
from app.schemas.site_import import (
    ImportCollection,
    ImportPage,
    ImportPlan,
    ImportProduct,
)
from app.services.redirects.commands import list_redirects, save_redirects
from app.services.redirects.from_import import redirects_from_plan
from app.services.sites.context import active_site_id

OLD = "https://joycerobins.com"


def _site(db: Session) -> None:
    site_id = active_site_id(db)
    for path, title in (("/", "Home"), ("/about", "About"), ("/the-tagua-nut-story", "The Tagua Nut Story"),
                        ("/jewelry/earrings", "Earrings"), ("/jewelry/bracelets", "Bracelets")):
        db.add(CmsPage(site_id=site_id, path=path, title=title, template="content", content_json={}))
    for slug, title, category in (("red-black", "Dyed Slices (Red/Black)", "earrings"), ("untitled", "Untitled", "earrings"),
                                  ("untitled-2", "Untitled", "earrings"), ("lava", "Lava, Silver", "bracelets")):
        db.add(Media(site_id=site_id, file_key=slug, slug=slug, title=title, collection="jewelry", category=category,
                     media_role="media_image", file_path=f"/media/{slug}.webp"))
    db.commit()


def _plan() -> ImportPlan:
    def product(path: str, title: str) -> ImportProduct:
        return ImportProduct(source_url=f"{OLD}{path}", path=path, title=title)

    return ImportPlan(
        source="squarespace", source_url=OLD, site_title="Joyce Robins",
        pages=[ImportPage(source_url=f"{OLD}/", path="/", title="Home", kind="home"),
               ImportPage(source_url=f"{OLD}/about", path="/about", title="About", kind="text"),
               ImportPage(source_url=f"{OLD}/new-page-1", path="/new-page-1", title="The Tagua Nut Story", kind="text"),
               ImportPage(source_url=f"{OLD}/gone", path="/gone", title="Nothing like it now", kind="text")],
        collections=[
            ImportCollection(source_url=f"{OLD}/earrings", path="/earrings", title="Earrings", products=[
                product("/earrings/red-black-3-inches", "Dyed Slices (Red/Black) - 3 inches"),
                product("/earrings/abc123", ""),
                product("/earrings/def456", ""),
            ]),
            ImportCollection(source_url=f"{OLD}/bracelets-1", path="/bracelets-1", title="Bracelets", products=[
                product("/bracelets-1/lava-7-inches", "Lava, Silver - 7 inches"),
            ]),
        ],
    )


def test_each_old_address_leads_to_its_page_now(db: Session) -> None:
    _site(db)

    assert redirects_from_plan(db, _plan()) == {
        "/new-page-1": "/the-tagua-nut-story",
        "/earrings": "/jewelry/earrings",
        "/earrings/red-black-3-inches": "/jewelry/earrings/red-black",
        "/earrings/abc123": "/jewelry/earrings/untitled",
        "/earrings/def456": "/jewelry/earrings/untitled-2",
        "/bracelets-1": "/jewelry/bracelets",
        "/bracelets-1/lava-7-inches": "/jewelry/bracelets/lava",
    }


def test_saving_again_updates_an_old_address(db: Session) -> None:
    save_redirects(db, {"/earrings": "/jewelry"})
    save_redirects(db, {"/earrings": "/jewelry/earrings", "/about-me": "/about"})

    assert list_redirects(db) == [
        {"from_path": "/about-me", "to_path": "/about"},
        {"from_path": "/earrings", "to_path": "/jewelry/earrings"},
    ]
