import json
import re
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlsplit

import pytest
from PIL import Image
from sqlalchemy import select

from app.core import config
from app.models import CmsPage, Media, SiteRedirect
from app.services.cms_pages._serializers import serialize_page_row
from app.services.export import picture_first as checker
from app.services.site_config.commands import ensure_site_config_row
from app.services.site_import.squarespace.reader import read_squarespace_site
from app.services.sites.commands import create_site
from app.services.sites.context import use_site
from app.utils.scripts import import_squarespace as cli
from tests.support.helpers.site_import import BASE
from tests.support.helpers.site_import_gate import exact_state
from tests.support.helpers.site_import_picture_first import (
    assert_drawable,
    page_values,
)
from tests.support.helpers.site_import_saved import deny_network, snapshot
from tests.support.helpers.site_import_shop import (
    CAPTIONS,
    GALLERIES,
    OUTSIDE,
    SHOPS,
    ShopFetcher,
    pixels,
    save,
    source,
)


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    deny_network(monkeypatch)


def setup(db, tmp_path, monkeypatch, mode="live", inline_markup=False):
    bodies, assets, expected = source()
    if inline_markup:
        # Same displayed Home, different whitespace and inline formatting on its copy.
        alias = json.loads(bodies["/thanks?format=json"])
        for caption in CAPTIONS:
            alias["mainContent"] = alias["mainContent"].replace(
                caption, "<strong>" + caption.replace(" ", "  ") + "</strong>",
            )
        bodies["/thanks?format=json"] = json.dumps(alias)
        banners = [
            " <strong>- CODE: SAVE at checkout.</strong>",
            " - <strong>CODE: SAVE at checkout.</strong>",
            " <span>– CODE:</span><em> SAVE at checkout.</em>",
            " — <b>code: SAVE</b> at checkout.",
        ]
        for (path, title), banner in zip(SHOPS, banners, strict=True):
            data = json.loads(bodies[path + "?format=json"])
            data["collection"].update(
                description="<p>" + title + banner + "</p>",
                seoTitle=title + " pictures" + banner,
                seoDescription="<p>" + title + " studio pictures" + banner + "</p>",
            )
            for item in data["items"]:
                item["body"] = item["body"].replace("</p>", banner + "</p>", 1)
            bodies[path + "?format=json"] = json.dumps(data)
    fetcher = ShopFetcher(bodies, assets)
    monkeypatch.setattr(cli, "HttpFetcher", lambda *a, **k: fetcher)
    site = create_site(db, name="Synthetic Jewelry Studio")
    with use_site(site.id):
        cfg = ensure_site_config_row(db)
        cfg.identity_json = {**cfg.identity_json, "page_design": "picture_first"}
        db.commit()
    runs = []

    def workspace(*a):
        p = tmp_path / f"run-{len(runs)}"
        p.mkdir()
        runs.append(p)
        return p

    monkeypatch.setattr(cli, "import_workspace", workspace)

    def no_provider(*a, **k):
        pytest.fail("Picture First must not organize or dress from a starter")

    monkeypatch.setattr(cli, "organize_import", no_provider)
    monkeypatch.setattr(cli, "stage_design_db", no_provider)
    args = ["--site", site.slug]
    saved = None
    if mode == "saved":
        saved = tmp_path / "source"
        save(saved, bodies, assets)
        args += ["--saved", str(saved)]
    else:
        args += ["--from", BASE]
    return site, args, runs, expected, saved


def test_reader_keeps_products_and_merges_any_exact_home_copy():
    bodies, assets, expected = source()
    plan = read_squarespace_site(BASE, ShopFetcher(bodies, assets), picture_first=True)
    galleries = {p.path: p for p in plan.pages if p.kind == "gallery"}
    assert set(galleries) == set(GALLERIES), "products must be read as gallery pages"
    assert plan.aliases["/thanks"] == "/"
    assert "/thanks" not in {p.path for p in plan.pages}
    assert {"/empty", "/about"} <= {p.path for p in plan.pages}
    for path, title in SHOPS:
        page = galleries[path]
        assert page.title == title
        images = [b for b in page.blocks if b.type == "image"]
        assert len(images) == 3
        assert [urlsplit(b.source_path).path for b in images] == [
            f"{path}/old-product-{i}" for i in range(3)
        ]
        assert not any("Squarespace products" in r["reason"] for r in page.not_moved)
    assert len(expected) == 21


@pytest.mark.parametrize("mode", ["live", "saved"])
@pytest.mark.parametrize("inline_markup", [False, True])
def test_actual_preview_apply_gate_fields_home_and_redirects(
    db, tmp_path, monkeypatch, capsys, mode, inline_markup
):
    site, args, runs, expected, saved = setup(db, tmp_path, monkeypatch, mode, inline_markup)
    args += ["--collection", "jewelry"]
    before = exact_state(db, site)
    saved_before = snapshot(saved) if saved else None
    actual = checker.subprocess.run
    checked = []

    def child(argv, **kwargs):
        assert kwargs.get("timeout") and kwargs["timeout"] <= 60
        assert exact_state(db, site) == before, "checker must run before site mutation"
        assert argv[-1] == "--include-html"
        directory = Path(argv[-2])
        snap = {
            name: json.loads((directory / (name + ".json")).read_text())
            for name in ("site", "pages", "media")
        }
        result = actual(argv, **kwargs)
        assert result.returncode == 0, result.stderr
        drawn = json.loads(result.stdout)
        assert drawn["issues"] == [], drawn["issues"]
        required = {p["path"] for p in snap["pages"]["items"]}
        required.update(
            f"/{m['collection']}/{m['category']}/{m['slug']}"
            for m in snap["media"]["items"]
            if m.get("collection") and m.get("category") and m.get("slug")
        )
        assert required <= drawn["routes"].keys()
        checked.append((snap, drawn["routes"]))
        return result

    monkeypatch.setattr(checker.subprocess, "run", child)
    assert cli.main(args) == 0
    preview = capsys.readouterr()
    assert "Picture First check passed" in preview.out, preview.out + preview.err
    assert (
        json.loads((runs[-1] / "picture-first-check.json").read_text())["issues"] == []
    )
    assert exact_state(db, site) == before
    assert cli.main(args + ["--apply"]) == 0
    applied = capsys.readouterr()
    assert "Picture First check passed" in applied.out, applied.out + applied.err
    assert len(checked) == 2
    assert (
        json.loads((runs[-1] / "picture-first-check.json").read_text())["issues"] == []
    )
    if saved:
        assert snapshot(saved) == saved_before
    db.expire_all()
    pages = {
        p.path: p for p in db.scalars(select(CmsPage).where(CmsPage.site_id == site.id))
    }
    expected_paths = {
        "/",
        "/jewelry",
        "/about",
        "/empty",
        *[
            "/jewelry/" + ("bracelets" if p == "/bracelets-1" else p[1:])
            for p in GALLERIES
        ],
    }
    assert set(pages) == expected_paths
    collection = pages["/jewelry"]
    assert (collection.title, collection.template) == ("Jewelry", "media")
    children = sorted(
        [p for p in pages.values() if p.nav_parent_id == collection.id],
        key=lambda p: p.nav_order,
    )
    assert [p.path for p in children] == [
        "/jewelry/latest",
        "/jewelry/earrings",
        "/jewelry/necklaces",
        "/jewelry/bracelets",
        "/jewelry/tagua-line",
    ]
    assert pages["/jewelry/latest"].title == "Welcome"
    top = sorted(
        [p for p in pages.values() if p.show_in_nav and p.nav_parent_id is None],
        key=lambda p: p.nav_order,
    )
    assert [p.path for p in top] == ["/about", "/jewelry"]
    assert all(p.content_json["opens_as"] == "grid" for p in children)
    assert "opens_as" not in collection.content_json
    rows = list(
        db.scalars(
            select(Media).where(Media.site_id == site.id, Media.is_deleted.is_(False))
        )
    )
    works = [m for m in rows if m.collection == "jewelry"]
    assert len(works) == 21
    redirects = {
        r.from_path: r.to_path
        for r in db.scalars(select(SiteRedirect).where(SiteRedirect.site_id == site.id))
    }
    for old in GALLERIES:
        assert redirects[old] == "/jewelry/" + (
            "bracelets" if old == "/bracelets-1" else old[1:]
        )
    assert redirects["/thanks"] == "/"
    snap, routes = checked[-1]
    checked_pages = snap["pages"]["items"]
    checked_paths = {p["id"]: p["path"] for p in checked_pages}
    stored_paths = {p.id: p.path for p in pages.values()}
    for candidate in checked_pages:
        persisted_page = serialize_page_row(pages[candidate["path"]])
        for key in candidate.keys() - {
            "id",
            "created_at",
            "updated_at",
            "nav_parent_id",
        }:
            assert candidate[key] == persisted_page[key]
        assert checked_paths.get(candidate["nav_parent_id"]) == stored_paths.get(
            persisted_page["nav_parent_id"]
        )
    snap_works = {
        (m["category"], m["sort_order"]): m
        for m in snap["media"]["items"]
        if m.get("collection") == "jewelry"
    }
    for want in expected:
        row = next(
            m
            for m in works
            if m.category == want["category"] and m.sort_order == want["order"]
        )
        assert row.title == want["title"]
        assert (row.size or None) == want["size"]
        assert row.description == want["description"]
        assert row.alt_text.strip()
        assert not row.tags_json, "stock/sold-out tags must not be persisted"
        if want["price"] is None:
            assert row.price in (None, "")
        else:
            assert isinstance(row.price, str)
            assert Decimal(re.sub(r"[^0-9.]", "", row.price)) == Decimal(want["price"])
        address = f"/{row.collection}/{row.category}/{row.slug}"
        assert redirects[want["source"]] == address, (
            "redirect must resolve to this stored picture"
        )
        assert address in routes
        for key in (
            "title",
            "description",
            "alt_text",
            "price",
            "size",
            "collection",
            "category",
            "sort_order",
        ):
            assert snap_works[(row.category, row.sort_order)][key] == getattr(row, key)
        with Image.open(
            config.MEDIA_DIR / row.file_path.removeprefix("/media/")
        ) as picture:
            actual_colour = picture.convert("RGB").getpixel((0, 0))
        assert isinstance(actual_colour, tuple)
        assert all(
            abs(a - b) <= 6
            for a, b in zip(actual_colour, pixels(want["image"])[1], strict=True)
        )
    by_path = {m.file_path: m for m in rows}
    home = page_values(pages["/"])
    assert [s["layout"] for s in pages["/"].content_json["sections"]] == ["slot_section.doorways"]
    photos = home[0]["doors"]
    assert len(photos) == 2
    assert [p["title"] for p in photos] == ["Joyce Robins Jewelry", "Mary Silverwood Estate"]
    assert photos[0]["photo"]["alt"] == "Multi_Colr_Necklace_002.JPG"
    assert all(
        p["photo"]["alt"].strip() and p["photo"]["path"] in by_path for p in photos
    )
    assert photos[0]["action"]["href"] == "/jewelry"
    assert photos[0]["action"]["label"] == "See the jewelry"
    assert photos[1]["action"]["href"] == OUTSIDE
    assert photos[1]["action"]["label"] == "Visit Mary Silverwood Estate"
    assert "please click here" not in json.dumps(home).casefold()
    assert "/mary-silverwood-estate" not in pages
    assert len(rows) == len(works) + 2
    for index, door in enumerate(photos, 1):
        with Image.open(config.MEDIA_DIR / by_path[door["photo"]["path"]].file_path.removeprefix("/media/")) as picture:
            actual_colour = picture.convert("RGB").getpixel((0, 0))
        assert isinstance(actual_colour, tuple)
        assert all(abs(a - b) <= 6 for a, b in zip(actual_colour, pixels(f"https://images.example/doorway-{index}.png")[1], strict=True))
    for page in pages.values():
        assert page.published
        assert_drawable(page)
    persisted = json.dumps(
        [
            [
                (p.title, p.content_json, p.seo_title, p.seo_description)
                for p in pages.values()
            ],
            [
                (m.title, m.description, m.price, m.size, m.alt_text, m.tags_json)
                for m in rows
            ],
        ],
        default=str,
    )
    assert "CODE:" not in persisted.upper() and "CHECKOUT" not in persisted.upper()
    assert "SAVE" not in persisted.upper()
    if inline_markup:
        for path, title in SHOPS:
            gallery = pages["/jewelry/" + ("bracelets" if path == "/bracelets-1" else path[1:])]
            assert gallery.content_json["page_header"]["intro"] == title
            assert gallery.seo_title == title + " pictures"
            assert gallery.seo_description == title + " studio pictures"
    records = json.loads((runs[-1] / "not-moved.json").read_text())
    titles = [r for r in records if r["reason"] == "title written, please check"]
    assert len(titles) == 12
    expected_titles = {w["title"] for w in expected if ", picture " in w["title"]}
    assert {r["text"] for r in titles} == expected_titles
    for r in titles:
        assert r["page"] in GALLERIES
        assert (
            f"{r['page']}: title written, please check" in applied.out
            and r["text"] in applied.out
        )
    omitted = [r for r in records if r["page"] == "/" and r["reason"].startswith("not moved:")]
    assert all(caption in json.dumps(omitted) for caption in CAPTIONS)
    assert "From Taos" in applied.out
    assert not any("Squarespace products" in r["reason"] for r in records)
    assert set(GALLERIES) <= {
        r["page"] for r in records if r["reason"].startswith("menu place not moved:")
    }
    assert OUTSIDE in applied.out and "moved" in applied.out.casefold(), (
        "moved doorway link must be reported"
    )


@pytest.mark.parametrize(
    "options", [[], ["--apply"], ["--apply", "--fresh"], ["--apply", "--replace"]]
)
@pytest.mark.parametrize("mode", ["live", "saved"])
def test_missing_collection_refuses_before_any_site_mutation(
    db, tmp_path, monkeypatch, capsys, options, mode
):
    site, args, _runs, _expected, _saved = setup(db, tmp_path, monkeypatch, mode)
    before = exact_state(db, site)

    def forbidden(*a, **k):
        pytest.fail("mutation attempted before missing-collection refusal")

    monkeypatch.setattr(cli, "apply_spec", forbidden)
    monkeypatch.setattr(cli, "clear_site_content_db", forbidden)
    assert cli.main(args + options) == 1
    output = capsys.readouterr()
    assert "--collection" in output.out + output.err
    assert exact_state(db, site) == before


@pytest.mark.parametrize("mode", ["live", "saved"])
@pytest.mark.parametrize("fault", ["asset", "drawing"])
def test_shop_failures_preserve_existing_site_before_fresh_or_replace(
    db, tmp_path, monkeypatch, capsys, mode, fault
):
    site, args, runs, _expected, saved = setup(db, tmp_path, monkeypatch, mode)
    args += ["--collection", "jewelry"]
    assert cli.main(args + ["--apply"]) == 0
    capsys.readouterr()
    before = exact_state(db, site)
    if saved and fault == "asset":
        manifest = json.loads((saved / "pictures/manifest.json").read_text())
        (saved / "pictures" / manifest["downloaded"][0]["file"]).unlink()
    source_before = snapshot(saved) if saved else None
    original = cli.build_picture_first_spec

    def broken(*a, **kw):
        spec = original(*a, **kw)
        if fault == "asset" and not saved:
            next(m for m in spec.media if m.category == "earrings").image_url = "https://images.example/missing.png"
        elif fault == "drawing":
            page = next(p for p in spec.pages if p.path == "/about")
            page.content["sections"][0]["content"]["values"]["unrendered_words"] = "Never silently lose these words."
        return spec

    monkeypatch.setattr(cli, "build_picture_first_spec", broken)
    for options in (["--apply", "--fresh"], ["--apply", "--replace"], []):
        assert cli.main(args + options) == (0 if fault == "drawing" and not options else 1)
        issues = json.loads((runs[-1] / "picture-first-check.json").read_text())["issues"]
        assert issues
        assert exact_state(db, site) == before
        if saved:
            assert snapshot(saved) == source_before
