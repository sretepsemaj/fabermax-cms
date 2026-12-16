"""Shop edge rules, genuine Home copies and source-led collection precedence."""

import json
from dataclasses import asdict

import pytest

from app.schemas.site_import import ImportBlock, ImportPage
from app.services.site_import.apply.descriptions import prepare_descriptions
from app.services.site_import.apply.picture_first import build_picture_first_spec
from app.services.site_import.apply.picture_first_shop import (
    CollectionRequired,
    picture_fields,
)
from app.services.site_import.apply.specs import ApplySpec
from app.services.site_import.squarespace.fidelity_html import read_fidelity_html
from app.services.site_import.squarespace.picture_first_shop import clean_banner
from app.services.site_import.squarespace.reader import read_squarespace_site
from tests.support.helpers.site_import import BASE
from tests.support.helpers.site_import_picture_first import (
    PictureFirstFetcher,
    picture_first_source,
)
from tests.support.helpers.site_import_saved import deny_network
from tests.support.helpers.site_import_shop import ShopFetcher, source


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    deny_network(monkeypatch)


def read(bodies, assets):
    return read_squarespace_site(BASE, ShopFetcher(bodies, assets), picture_first=True)


@pytest.mark.parametrize("separator", ["-", "–", "—"])
@pytest.mark.parametrize("size", ["3 inches", "2.5 INCH", "1 Inch", "10 INCHES"])
def test_product_size_only_at_end(separator, size):
    block = ImportBlock(
        type="image",
        source_data={
            "product": True,
            "title": f"Beads {separator} {size}",
            "price": "39.50",
        },
    )
    page = ImportPage(
        source_url=BASE, path="/shop", title="Shop", kind="gallery", blocks=[block]
    )
    assert picture_fields(block, page, 0, ApplySpec()) == ("Beads", "39.50", size)
    for title in (
        f"Beads {separator} {size} in silver",
        "Circle - 2 cm",
        "Beads 3 inches",
        "Beads",
    ):
        block.source_data["title"] = title
        assert picture_fields(block, page, 0, ApplySpec()) == (title, "39.50", None)
    block.source_data.update(product=False, title=f"Pastel {separator} {size}")
    assert (
        picture_fields(block, page, 0, ApplySpec())[0] == f"Pastel {separator} {size}"
    )


@pytest.mark.parametrize(
    "amount,expected",
    [("12.50", "12.50"), ("0.00", None), (None, None), ("-1", None), ("NaN", None)],
)
def test_product_price_has_no_stock_state(amount, expected):
    block = ImportBlock(
        type="image",
        source_data={
            "product": True,
            "title": "Beads",
            "price": amount,
            "sold_out": True,
        },
    )
    page = ImportPage(
        source_url=BASE, path="/shop", title="Shop", kind="gallery", blocks=[block]
    )
    assert picture_fields(block, page, 0, ApplySpec())[1] == expected


def test_empty_shop_still_requires_collection_and_source_is_not_rewritten():
    bodies, assets, _ = source()
    data = json.loads(bodies["/earrings?format=json"])
    data["items"] = []
    data["collection"].update(
        seoTitle=data["collection"]["title"],
        seoDescription=data["collection"]["description"],
    )
    bodies["/earrings?format=json"] = json.dumps(data)
    original = dict(bodies)
    plan = read(bodies, assets)
    plan.collections = [c for c in plan.collections if c.path == "/earrings"]
    plan.pages = [
        p for p in plan.pages if p.path in {"/", "/earrings", "/about", "/empty"}
    ]
    with pytest.raises(CollectionRequired, match="--collection"):
        build_picture_first_spec(plan)
    spec = build_picture_first_spec(plan, collection="jewelry")
    shop = next(p for p in spec.pages if p.path == "/jewelry/earrings")
    assert shop.parent_path == "/jewelry" and shop.picture_count == 0
    assert shop.content["opens_as"] == "grid"
    assert "CODE:" not in json.dumps(asdict(spec))
    assert bodies == original


def test_source_hub_wins_without_changing_any_mary_mapping_field():
    bodies, _, _ = picture_first_source()
    plan = read_squarespace_site(
        BASE, PictureFirstFetcher(overrides=bodies), picture_first=True
    )
    assert asdict(build_picture_first_spec(plan, collection="ignored")) == asdict(
        build_picture_first_spec(plan)
    )
    assert any(
        p.path == "/portfolios/landscapes-series"
        for p in build_picture_first_spec(plan).pages
    )


def test_only_home_copies_merge_and_alias_never_becomes_a_hub():
    bodies, assets, _ = source()
    # IDs differ on /thanks, while displayed words/pictures stay identical.
    plan = read(bodies, assets)
    assert plan.aliases["/thanks"] == "/"
    spec = build_picture_first_spec(plan, collection="jewelry")
    assert all(p.parent_path != "/thanks" for p in spec.pages)
    bodies["/thanks?format=json"] = bodies["/thanks?format=json"].replace(
        "From Taos", "Different words"
    )
    for path, original in [("/empty-copy", "/empty"), ("/text-copy", "/about")]:
        bodies[path + "?format=json"] = bodies[original + "?format=json"]
        bodies["/sitemap.xml"] = bodies["/sitemap.xml"].replace(
            "</urlset>", f"<url><loc>{BASE}{path}</loc></url></urlset>"
        )
    plan = read(bodies, assets)
    assert {"/thanks", "/empty", "/empty-copy", "/about", "/text-copy"} <= {
        p.path for p in plan.pages
    }
    assert "/thanks" not in plan.aliases


@pytest.mark.parametrize("copy", [
    "<p>Hello  world</p>",
    "<p><strong>Hello</strong> <em>world</em></p>",
    "<p>Hello\n<span>world</span></p>",
])
def test_home_copy_ignores_inline_formatting_but_keeps_words_pictures_and_links(copy):
    bodies, assets, _ = source()
    home = json.loads(bodies["/?format=json"])
    tail = '<p><a href="/latest">See pictures</a></p><img src="https://images.example/doorway-1.png">'
    home["mainContent"] = "<p>Hello world</p>" + tail
    bodies["/?format=json"] = json.dumps(home)
    alias = {**home, "mainContent": copy + tail}
    bodies["/thanks?format=json"] = json.dumps(alias)
    plan = read(bodies, assets)
    assert plan.aliases["/thanks"] == "/"
    spec = build_picture_first_spec(plan, collection="jewelry")
    assert spec.destinations["/thanks"] == "/"
    assert "/thanks" not in {page.path for page in spec.pages}
    for old, new in [("world", "elsewhere"), ("doorway-1", "doorway-2"), ('href="/latest"', 'href="/about"')]:
        bodies["/thanks?format=json"] = json.dumps({
            **alias, "mainContent": alias["mainContent"].replace(old, new),
        })
        changed = read(bodies, assets)
        assert "/thanks" not in changed.aliases
        assert "/thanks" in {page.path for page in changed.pages}


@pytest.mark.parametrize("banner", [
    " <strong>- CODE: SAVE at checkout.</strong>",
    " - <strong>CODE: SAVE at checkout.</strong>",
    " <span>— co</span><em>de:</em> SAVE at checkout.",
    " &ndash; <b>CODE:</b> SAVE\nat checkout.",
])
def test_banner_suffix_crosses_inline_markup_not_paragraphs(banner):
    original = ('<p>Earrings &amp; silver' + banner + '</p>'
                '<p>Keep <a href="/about">the story</a>.</p>'
                '<img src="https://images.example/photo.png">')
    cleaned = clean_banner(original)
    reader = read_fidelity_html(cleaned, BASE)
    assert [block.text for block in reader.blocks if block.text] == [
        "Earrings & silver", "Keep the story.",
    ]
    assert [(link.text, link.href) for link in reader.links] == [("the story", "/about")]
    assert reader.blocks[-1].image_url == "https://images.example/photo.png"
    assert "SAVE" not in cleaned and "checkout" not in cleaned
    assert not read_fidelity_html(clean_banner("<p>" + banner + "</p>"), BASE).blocks
    assert clean_banner(" - CODE: SAVE") == ""
    untouched = '<p>Code: meaningful words <em>and formatting</em>.</p>'
    assert clean_banner(untouched) == untouched


def test_missing_titles_do_not_use_alt_and_descriptions_keep_priority():
    bodies, assets, _ = source()
    spec = build_picture_first_spec(read(bodies, assets), collection="jewelry")
    prepare_descriptions(spec, "Studio")
    latest = [m for m in spec.media if m.category == "latest"]
    assert [m.title for m in latest] == [f"Welcome, picture {i}" for i in range(1, 10)]
    assert latest[0].alt_text == "A source alt"
    assert latest[1].alt_text == "Welcome, picture 2 — Studio"
    assert all(m.alt_text for m in spec.media)


def test_home_reports_unsupported_descendants_but_not_component_wrappers():
    bodies, assets, _ = source()
    data = json.loads(bodies["/?format=json"])
    data["mainContent"] += (
        '<div class="sqs-block-html sqs-block-website-component"><video id="real-video"></video><p>Unplaced closing words.</p></div>'
    )
    bodies["/?format=json"] = json.dumps(data)
    spec = build_picture_first_spec(read(bodies, assets), collection="jewelry")
    records = [r for r in spec.not_moved if r["page"] == "/"]
    assert any(r["reason"] == "not moved: video" for r in records)
    assert any(
        r["reason"] == "not moved: Home words have no drawable slot" for r in records
    )
    assert not any("website-component" in r["reason"] for r in records)


def test_doorway_named_by_the_heading_above_its_link_and_heading_captions():
    """Joyce's real Home: each name, its "please click here" link and each caption are separate blocks."""
    from tests.support.helpers.site_import_shop import CAPTIONS, OUTSIDE, wrapper

    def words(text, number):
        return wrapper("html", f"<h3><strong>{text}</strong></h3>", number)

    def picture(number, link=""):
        img = f'<img src="https://images.example/doorway-{number}.png">'
        return wrapper("image", f'<figure>{f"<a href={chr(34)}{link}{chr(34)}>{img}</a>" if link else img}</figure>', 10 + number)

    split = "".join([
        words("JOYCE ROBINS JEWELRY", 1),
        wrapper("html", '<p><a href="/latest"><strong>PLEASE CLICK HERE</strong></a></p>', 2),
        picture(1, "http://www.studio.example/latest"),
        words("MARY SILVERWOOD ESTATE", 3),
        wrapper("html", f'<p><a href="{OUTSIDE}"><strong>PLEASE CLICK HERE</strong></a></p>', 4),
        picture(2), words(CAPTIONS[0], 5),
        picture(3), words(CAPTIONS[1], 6),
    ])
    bodies, assets, _ = source()
    for path in ("/", "/thanks"):
        page = json.loads(bodies[f"{path}?format=json"])
        page["mainContent"] = split.replace("block-", "alias-block-") if path == "/thanks" else split
        bodies[f"{path}?format=json"] = json.dumps(page)
    spec = build_picture_first_spec(read(bodies, assets), collection="jewelry")

    home = next(p for p in spec.pages if p.path == "/")
    sections = home.content["sections"]
    assert len(sections) == 1 and sections[0]["layout"] == "slot_section.doorways"
    doors = sections[0]["content"]["values"]["doors"]
    assert [door["title"] for door in doors] == ["Joyce Robins Jewelry", "Mary Silverwood Estate"]
    assert [door["action"]["href"] for door in doors] == ["/jewelry", OUTSIDE]
    assert not any(p.path == "/mary-silverwood-estate" for p in spec.pages)
    moved = [r for r in spec.not_moved if r.get("page") == "/"]
    assert all(caption in json.dumps(moved) for caption in CAPTIONS)
    assert [m.image_url for m in spec.media if m.media_role == "home_image"] == [
        "https://images.example/doorway-1.png", "https://images.example/doorway-2.png"]
    assert "PLEASE CLICK HERE" not in json.dumps(home.content).upper()
