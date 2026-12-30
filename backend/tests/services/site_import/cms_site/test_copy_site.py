"""Copying a site already in FaberMax into a new Picture First site, offline, on a temporary database."""
from __future__ import annotations

import io

import pytest
from PIL import Image
from sqlalchemy import func, select

from app.core.config import MEDIA_URL_PREFIX
from app.models import CmsPage, Media
from app.services.media._storage import media_url_to_path
from app.services.menu.queries import get_menu_db
from app.services.site_import.cms_site.reader import SiteMediaFetcher, read_cms_site
from app.services.site_import.fetch import ImportFetchError
from app.services.sites.commands import create_site
from app.services.sites.context import use_site
from app.utils.scripts import import_squarespace as cli
from tests.support.helpers.site_import_saved import deny_network

SERIES = {"unspoken": ["Absence of Language", "Giving up the Ghosts"], "botanicals": ["Bosque"]}


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    deny_network(monkeypatch)


def _picture(db, site, role: str, folder: str, name: str, status: str = "published", **fields) -> Media:
    address = f"{MEDIA_URL_PREFIX.rstrip('/')}/sites/{site.public_id}/images/{folder}/webp/{name}.png"
    path = media_url_to_path(address)
    assert path is not None
    path.parent.mkdir(parents=True, exist_ok=True)
    buffer = io.BytesIO()
    Image.new("RGB", (8, 8), "teal").save(buffer, format="PNG")
    path.write_bytes(buffer.getvalue())
    media = Media(site_id=site.id, file_key=name, slug=name, media_type="image", media_role=role, status=status,
                  file_path=address, mime_type="image/png", **fields)
    db.add(media)
    db.flush()
    return media


def _page(db, site, path: str, template: str, title: str, content: dict, *, order=None, parent=None, nav=True,
          published=True) -> CmsPage:
    page = CmsPage(site_id=site.id, path=path, template=template, title=title, content_json=content, published=published,
                   show_in_nav=nav, nav_order=order, nav_parent_id=parent.id if parent else None, seo_title=title)
    db.add(page)
    db.flush()
    return page


def _photo(media: Media, alt: str) -> dict:
    return {"alt": alt, "link": None, "path": media.file_path, "shape": "natural", "source": "path", "thumb_path": ""}


def _values(layout: str, values: dict) -> dict:
    return {"id": layout, "type": "slot_section", "layout": f"slot_section.{layout}",
            "content": {"source": "<section>drawing</section>", "values": values}}


@pytest.fixture
def source(db):
    """A site drawn the old way, shaped like Wendy's: Home, a series hub with series, About, Writing, Contact."""
    site = create_site(db, name="Old Studio", slug="old-studio")
    hero = _picture(db, site, "home_image", "home", "hero")
    portrait = _picture(db, site, "content_image", "content", "portrait")
    pieces = {}
    for category, titles in SERIES.items():
        for order, title in enumerate(titles):
            pieces[title] = _picture(db, site, "media_image", "library", f"{category}-{order}", collection="gallery",
                                     category=category, sort_order=order, title=title, alt_text=title,
                                     description=f"Size: {order + 9} × 30 inches\n\nMixed media")
    _picture(db, site, "media_image", "library", "draft", "draft", collection="gallery", category="unspoken", title="Unfinished")
    _page(db, site, "/", "home", "Home", {"schema": "page.sections.v1", "sections": [
        _values("hero", {"intro": "One foot in the canoe.", "photo": _photo(hero, "Bosque, a triptych"),
                         "action": {"href": "/gallery", "label": "See the series"}}),
        _values("text", {"body": "I am a writer and an artist."}),
        _values("collections", {"collections": [
            {"link": {"href": "/gallery", "label": "Series"}, "photo": _photo(pieces["Bosque"], "Bosque")}]}),
    ]}, nav=False)
    hub_content = {"show_page_header": True, "page_header": {"eyebrow": "", "heading": "Series", "intro": ""},
                   "source": {"mode": "filtered", "media_role": "media_image", "collection": "gallery"}}
    hub = _page(db, site, "/gallery", "media", "Series", hub_content, order=1)
    _page(db, site, "/about", "content", "About", {"schema": "page.sections.v1", "sections": [
        # Stored with the words before the picture, as Wendy's live About is: the picture still goes with them.
        _values("feature_split", {"title": "Artist Statement", "story": "I have made art.\n\nI work in series.",
                                  "photo": _photo(portrait, "About")})]}, order=3)
    _page(db, site, "/contact", "contact", "Contact", {"schema": "page.sections.v1", "sections": [
        _values("contact_visit", {"email": {"href": "mailto:artist@studio.example", "label": "artist@studio.example"},
                                  "title": "Contact"})]}, order=4)
    _page(db, site, "/writing", "content", "Writing", {"schema": "page.sections.v1", "sections": [
        {"id": "w", "type": "content_hero", "layout": "content_hero.centered", "content": {
            "eyebrow": "", "headline": "Writing", "body": "Two passions.\nOne practice.",
            "image": {"alt": "", "path": "", "source": "path"}}}]}, order=5)
    _page(db, site, "/drafts", "content", "Drafts", {"sections": []}, order=6, published=False)
    for order, category in enumerate(SERIES, 1):
        _page(db, site, f"/gallery/{category}", "media", category.capitalize(),
              {**hub_content, "page_header": {"heading": category.capitalize(), "intro": ""}}, order=order, parent=hub)
    db.commit()
    return site


def test_the_plan_is_the_shape_a_website_import_gives(db, source):
    plan = read_cms_site(db, source)
    assert plan.source == "cms" and plan.site_title == "Old Studio"
    assert [(p.path, p.kind) for p in plan.pages] == [
        ("/", "home"), ("/gallery", "text"), ("/gallery/unspoken", "gallery"), ("/gallery/botanicals", "gallery"),
        ("/about", "text"), ("/contact", "contact"), ("/writing", "text")]
    assert [(link.text, link.href) for link in plan.navigation] == [
        ("Series", "/gallery"), ("About", "/about"), ("Contact", "/contact"), ("Writing", "/writing")]
    pages = {p.path: p for p in plan.pages}
    assert [(b.href, b.alt) for b in pages["/gallery"].blocks] == [
        ("/gallery/unspoken", "Unspoken"), ("/gallery/botanicals", "Botanicals")]
    assert [b.source_data["title"] for b in pages["/gallery/unspoken"].blocks] == SERIES["unspoken"]
    assert pages["/gallery/unspoken"].blocks[1].source_data["description"] == "<p>Size: 10 × 30 inches</p><p>Mixed media</p>"
    assert [(b.type, b.text) for b in pages["/about"].blocks] == [
        ("heading", "Artist Statement"), ("image", ""), ("paragraph", "I have made art."), ("paragraph", "I work in series.")]
    assert [b.text for b in pages["/writing"].blocks] == ["Two passions.", "One practice."]
    assert pages["/contact"].emails == ["artist@studio.example"] and pages["/contact"].blocks == []
    assert [b.type for b in pages["/"].blocks] == ["image", "paragraph", "paragraph", "image"]
    assert plan.notes == ["Left out /drafts: it is not published."]


def test_the_fetcher_hands_over_only_the_source_sites_own_pictures(db, source):
    other = create_site(db, name="Other")
    stranger = _picture(db, other, "home_image", "home", "stranger")
    db.commit()
    fetcher = SiteMediaFetcher(db, source)
    own = db.scalars(select(Media.file_path).where(Media.site_id == source.id)).first()
    data, mime = fetcher.get_file(own)
    assert data.startswith(b"\x89PNG") and mime == "image/png"
    for address in (stranger.file_path, "/etc/passwd", own.replace("hero", "../../../x")):
        with pytest.raises(ImportFetchError):
            fetcher.get_file(address)
    with pytest.raises(ImportFetchError):
        fetcher.get_text("/")


def test_cli_copies_the_site_into_a_new_picture_first_site_and_leaves_the_source_alone(db, source, tmp_path, monkeypatch, capsys):
    workspace = tmp_path / "run"
    workspace.mkdir()
    monkeypatch.setattr(cli, "import_workspace", lambda *a: workspace)
    before_pages = [(p.id, p.path, p.content_json) for p in db.scalars(select(CmsPage).where(CmsPage.site_id == source.id))]
    before_media = db.scalar(select(func.count()).select_from(Media).where(Media.site_id == source.id))
    target = create_site(db, name="New Studio", slug="newstudio")
    assert cli.main(["--site", "newstudio", "--copy-site", "old-studio"]) == 0
    assert "Nothing was changed on the site" in capsys.readouterr().out
    assert db.scalar(select(func.count()).select_from(CmsPage).where(CmsPage.site_id == target.id)) == 0
    assert cli.main(["--site", "newstudio", "--copy-site", "old-studio", "--apply"]) == 0
    capsys.readouterr()
    db.expire_all()
    pages = {p.path: p for p in db.scalars(select(CmsPage).where(CmsPage.site_id == target.id))}
    assert {path: (p.template, p.title) for path, p in pages.items()} == {
        "/": ("home", "Home"), "/gallery": ("media", "Series"), "/gallery/unspoken": ("media", "Unspoken"),
        "/gallery/botanicals": ("media", "Botanicals"), "/about": ("content", "About"),
        "/contact": ("contact", "Contact"), "/writing": ("content", "Writing")}
    assert all(p.published for p in pages.values())
    with use_site(target.id):
        menu = get_menu_db(db)
    assert [(item.path, item.label) for item in menu.items] == [
        ("/gallery", "Series"), ("/about", "About"), ("/contact", "Contact"), ("/writing", "Writing")]
    # Picture First lists the series on the Series page, not as menu entries (as for Mary's import).
    assert all(not item.children for item in menu.items)
    series = sorted((p.nav_order, p.path) for p in pages.values() if p.nav_parent_id == pages["/gallery"].id)
    assert [path for _, path in series] == ["/gallery/unspoken", "/gallery/botanicals"]
    copied = list(db.scalars(select(Media).where(Media.site_id == target.id, Media.media_role == "media_image")
                             .order_by(Media.category, Media.sort_order)))
    assert [(m.category, m.title) for m in copied] == [
        ("botanicals", "Bosque"), ("unspoken", "Absence of Language"), ("unspoken", "Giving up the Ghosts")]
    assert all(m.collection == "gallery" for m in copied)
    assert "Size: 10 × 30 inches" in copied[2].description and "Mixed media" in copied[2].description
    for media in db.scalars(select(Media).where(Media.site_id == target.id)):
        assert f"/sites/{target.public_id}/" in media.file_path
        stored = media_url_to_path(media.file_path)
        assert stored is not None and stored.is_file()
    assert "artist@studio.example" in str(pages["/contact"].content_json)
    about = pages["/about"].content_json["sections"]
    assert [(section["layout"], sorted(section["content"]["values"])) for section in about] == [
        ("slot_section.feature_split", ["photo", "story", "title"])]
    assert "I work in series." in about[0]["content"]["values"]["story"]
    db.expire_all()
    assert [(p.id, p.path, p.content_json) for p in db.scalars(select(CmsPage).where(CmsPage.site_id == source.id))] == before_pages
    assert db.scalar(select(func.count()).select_from(Media).where(Media.site_id == source.id)) == before_media


def test_cli_refuses_a_missing_source_or_copying_a_site_into_itself(db, source, capsys):
    assert cli.main(["--site", "old-studio", "--copy-site", "old-studio", "--apply"]) == 1
    assert cli.main(["--site", "old-studio", "--copy-site", "nowhere"]) == 1
    assert "cannot be copied into itself" in capsys.readouterr().err
