"""Live/saved CLI, real checker, look-only isolation and parser refusal evidence."""
import hashlib
import json
from copy import deepcopy
from pathlib import Path

import pytest
from sqlalchemy import select

from app.core import config
from app.db.base import Base
from app.models import CmsPage, SiteConfig
from app.models.header_nav import HeaderNavSettings
from app.schemas.media import MediaUploadFields
from app.services.export import picture_first as checker
from app.services.header_nav.commands import ensure_header_nav_row
from app.services.media.images.uploads import process_upload_db
from app.services.site_config.commands import ensure_site_config_row
from app.services.site_import.apply.picture_first import build_picture_first_spec
from app.services.site_import.look_read import font_choice, read_roles
from app.services.site_import.squarespace.reader import read_squarespace_site
from app.services.sites.commands import create_site
from app.services.sites.context import use_site
from app.utils.scripts import import_squarespace as cli
from tests.support.helpers.site_import import BASE, png_bytes
from tests.support.helpers.site_import_look import look_source
from tests.support.helpers.site_import_saved import deny_network, snapshot
from tests.support.helpers.site_import_shop import ShopFetcher, save


def state(db):
    db.expire_all()
    return deepcopy({table.name: [dict(row._mapping) for row in db.execute(select(table).order_by(*table.primary_key.columns))]
                     for table in Base.metadata.sorted_tables})


def setup(db, tmp_path, monkeypatch, mode="live", variant="roles"):
    deny_network(monkeypatch)
    bodies, assets, _ = look_source(variant)
    fetcher = ShopFetcher(bodies, assets)
    monkeypatch.setattr(cli, "HttpFetcher", lambda *a, **kw: fetcher)
    site = create_site(db, name="Synthetic Studio")
    with use_site(site.id):
        cfg = ensure_site_config_row(db)
        cfg.identity_json = {**cfg.identity_json, "page_design": "picture_first", "tagline": "Hand edited tagline"}
        header = ensure_header_nav_row(db)
        header.sticky = False
        header.show_bottom_border = False
        db.commit()
    create_site(db, name="Unrelated tenant")
    runs = []
    def workspace(*a):
        path = tmp_path / f"run-{len(runs)}"
        path.mkdir()
        runs.append(path)
        return path
    monkeypatch.setattr(cli, "import_workspace", workspace)
    args = ["--site", site.slug]
    saved = tmp_path / "saved"
    if mode == "saved":
        save(saved, bodies, assets)
        args += ["--saved", str(saved)]
    else:
        args += ["--from", BASE]
    return site, args, runs, fetcher, saved


@pytest.mark.parametrize("mode", ["live", "saved"])
def test_look_checked_and_saved_same_run(db, tmp_path, monkeypatch, capsys, mode):
    site, args, runs, _fetcher, saved = setup(db, tmp_path, monkeypatch, mode)
    before, files, source = state(db), snapshot(config.MEDIA_DIR), snapshot(saved)
    checked = []
    actual = checker.subprocess.run
    def child(argv, **kw):
        assert state(db) == before
        assert kw["timeout"] <= 60
        result = actual(argv, **kw)
        assert result.returncode == 0, result.stderr
        assert "From Taos" not in json.loads(result.stdout)["routes"]["/"]
        checked.append(json.loads((Path(argv[-2]) / "site.json").read_text()))
        return result
    monkeypatch.setattr(checker.subprocess, "run", child)
    assert cli.main(args + ["--collection", "jewelry"]) == 0
    assert "check passed" in capsys.readouterr().out
    assert state(db) == before and snapshot(config.MEDIA_DIR) == files
    assert cli.main(args + ["--collection", "jewelry", "--apply"]) == 0
    assert "check passed" in capsys.readouterr().out
    db.expire_all()
    cfg = db.scalar(select(SiteConfig).where(SiteConfig.site_id == site.id))
    assert cfg.identity_json["site_name"] == "joyce robins gallery" and cfg.identity_json["look"] == "own"
    assert cfg.theme_json["fonts"] == {role: "ubuntu" for role in ("primary", "heading", "brand", "nav")}
    assert checked[-1]["site_config"]["theme"]["fonts"] == cfg.theme_json["fonts"]
    assert checked[-1]["site_config"]["theme"]["colors"]["palette"] == cfg.theme_json["colors"]["palette"]
    palette = cfg.theme_json["colors"]["palette"]
    assert (palette["background"], palette["text"], palette["accent"]) == ("#ffffff", "#444444", "#73c3d3")
    home = db.scalar(select(CmsPage).where(CmsPage.site_id == site.id, CmsPage.path == "/"))
    doors = home.content_json["sections"][0]["content"]["values"]["doors"]
    assert [d["title"] for d in doors] == ["Joyce Robins Jewelry", "Mary Silverwood Estate"]
    assert doors[1]["action"]["href"] == "https://www.estate.example/archive?work=clouds#pastels"
    assert snapshot(saved) == source
    assert json.loads((runs[-1] / "look-report.json").read_text())["mode"] == "applied"


@pytest.mark.parametrize("mode", ["live", "saved"])
def test_look_only_hand_edits_and_minimal_saved(db, tmp_path, monkeypatch, capsys, mode):
    site, args, _runs, fetcher, saved = setup(db, tmp_path, monkeypatch, mode)
    assert cli.main(args + ["--collection", "jewelry", "--apply"]) == 0
    capsys.readouterr()
    db.expire_all()
    page = db.scalar(select(CmsPage).where(CmsPage.site_id == site.id, CmsPage.path == "/"))
    page.content_json = {"untouched": "not importer content", "sections": []}
    page.nav_label, page.nav_order, page.seo_description = "Edited menu", 92, "Edited SEO"
    cfg = db.scalar(select(SiteConfig).where(SiteConfig.site_id == site.id))
    cfg.identity_json = {**cfg.identity_json, "site_name": "Edited name", "look": "picture_first"}
    db.commit()
    def forbidden(*a, **kw):
        pytest.fail("look-only entered content import")
    for name in ("read_squarespace_site", "build_picture_first_spec", "apply_spec", "clear_site_content_db", "save_redirects", "check_import", "organize_import", "stage_design_db"):
        monkeypatch.setattr(cli, name, forbidden)
    if mode == "saved":
        for file in (saved / "raw").iterdir():
            if file.read_text().splitlines()[0] not in {BASE + "/", BASE + "/site.css"}:
                file.unlink()
        (saved / "plan.json").write_text(json.dumps({"source_url": BASE}))
    else:
        get = fetcher.get_text
        def read(url):
            assert url in {BASE + "/", BASE + "/site.css"}
            return get(url)
        monkeypatch.setattr(fetcher, "get_text", read)
        monkeypatch.setattr(fetcher, "get_file", forbidden)
    before, media, archived = state(db), snapshot(config.MEDIA_DIR), snapshot(saved)
    assert cli.main(args + ["--look-only"]) == 0
    assert state(db) == before and snapshot(config.MEDIA_DIR) == media
    assert cli.main(args + ["--look-only", "--apply"]) == 0
    after = state(db)
    for key in before:
        if key != SiteConfig.__tablename__:
            # Header changes only timestamps when settings are already identical.
            if key == HeaderNavSettings.__tablename__:
                for rows in (before[key], after[key]):
                    for row in rows:
                        row.pop("updated_at", None)
            assert after[key] == before[key], key
    for rows in (before[SiteConfig.__tablename__], after[SiteConfig.__tablename__]):
        for row in rows:
            if row["site_id"] == site.id:
                row.pop("updated_at", None)
                for key in ("site_name", "look"):
                    row["identity_json"].pop(key, None)
    assert before[SiteConfig.__tablename__] == after[SiteConfig.__tablename__]
    assert snapshot(config.MEDIA_DIR) == media and snapshot(saved) == archived


@pytest.mark.parametrize("missing", ["/", "/site.css"])
def test_missing_saved_look_atomic(db, tmp_path, monkeypatch, capsys, missing):
    _, args, runs, _, saved = setup(db, tmp_path, monkeypatch, "saved")
    file = saved / "raw" / (hashlib.sha256((BASE + missing).encode()).hexdigest()[:16] + ".txt")
    file.unlink()
    before, media, source = state(db), snapshot(config.MEDIA_DIR), snapshot(saved)
    assert cli.main(args + ["--look-only", "--apply"]) == 1
    assert "not read" in capsys.readouterr().err.lower()
    assert state(db) == before and snapshot(config.MEDIA_DIR) == media and snapshot(saved) == source
    assert json.loads((runs[-1] / "look-report.json").read_text())["mode"] == "refused"


@pytest.mark.parametrize("variant", ["roles", "independent", "variables", "face"])
def test_font_roles_and_layout(db, tmp_path, monkeypatch, variant):
    site, args, runs, _, _ = setup(db, tmp_path, monkeypatch, variant=variant)
    assert cli.main(args + ["--look-only", "--apply"]) == 0
    db.expire_all()
    cfg = db.scalar(select(SiteConfig).where(SiteConfig.site_id == site.id))
    fonts = cfg.theme_json["fonts"]
    assert [fonts[role] for role in ("primary", "heading", "brand", "nav")] == (["ubuntu"] * 4 if variant == "roles" else ["system-sans"] * 4 if variant == "face" else ["georgia" if variant == "independent" else "ubuntu", "georgia", "verdana", "trebuchet"])
    header = db.scalar(select(HeaderNavSettings).where(HeaderNavSettings.site_id == site.id))
    assert (header.layout_preset == "logo-site-center-links-below-center") == (variant == "variables")
    assert header.sticky is False and header.show_bottom_border is False
    report = json.loads((runs[-1] / "look-report.json").read_text())
    if variant == "independent":
        assert "generic category" in next(i for i in report["items"] if i["item"] == "font.primary")["reason"]
    if variant == "face":
        assert all(i["found"] is None and "unused" in i["reason"] for i in report["items"] if i["item"].startswith("font."))


@pytest.mark.parametrize('inner_wraps_brand', [True, False])
def test_layout_reads_only_container_arranging_title_and_menu(db, tmp_path, monkeypatch, inner_wraps_brand):
    _, args, runs, fetcher, _ = setup(db, tmp_path, monkeypatch)
    title, menu = '<h1 class="logo">Studio</h1>', '<nav><a href="/work">Work</a></nav>'
    inner = '<div class="header-inner">' + (title if inner_wraps_brand else '') + menu + '</div>'
    fetcher.bodies['/'] = '<link rel="stylesheet" href="/site.css"><header>' + ('' if inner_wraps_brand else title) + inner + '</header>'
    fetcher.bodies['/site.css'] = 'header{text-align:left}.header-inner,.absent{display:flex;flex-direction:column}'
    assert cli.main(args + ['--look-only']) == 0
    items = json.loads((runs[-1] / 'look-report.json').read_text())['items']
    layout = next(item for item in items if item['item'] == 'header.layout_preset')
    assert layout['found']['direction'] == ('column' if inner_wraps_brand else None)
    assert layout['set'] == ('logo-site-center-links-below-center' if inner_wraps_brand else 'logo-site-inline-split')


def test_words_only_joyce_proposal_report_and_application(db, tmp_path, monkeypatch, capsys):
    site, args, runs, _, _ = setup(db, tmp_path, monkeypatch, variant="joyce")
    cfg = db.scalar(select(SiteConfig).where(SiteConfig.site_id == site.id))
    cfg.identity_json = {**cfg.identity_json, "logo_media_key": "mistaken-necklace", "logo_alt_text": "Necklace"}
    db.commit()
    before = state(db)
    assert cli.main(args + ["--look-only"]) == 0
    assert state(db) == before
    printed = capsys.readouterr().out
    items = {i["item"]: i for i in json.loads((runs[-1] / "look-report.json").read_text())["items"]}
    assert items["title"]["found"] == items["title"]["set"] == "joyce robins gallery"
    assert "header" in items["title"]["reason"] and items["title"]["reason"] in printed
    assert items["logo"]["found"] is items["logo"]["set"] is None
    assert "No logo in the old header" in items["logo"]["reason"] and items["logo"]["reason"] in printed
    roles = ("primary", "heading", "brand", "nav")
    for role in roles:
        item = items["font." + role]
        assert item["found"] == "proxima-nova,sans-serif" and item["set"] == "montserrat"
        assert "free lookalike of Proxima Nova" in item["reason"]
        assert f'font.{role}: "{item["found"]}" -> "montserrat" — {item["reason"]}' in printed
    assert cli.main(args + ["--look-only", "--apply"]) == 0
    db.refresh(cfg)
    assert cfg.identity_json["site_name"] == "joyce robins gallery"
    assert cfg.identity_json["logo_media_key"] is cfg.identity_json["logo_alt_text"] is None
    assert cfg.theme_json["fonts"] == dict.fromkeys(roles, "montserrat")


def test_logo_ambiguity_and_category_fallback():
    raw = read_roles('<header><a class="site-title"><img src="/logo.png" alt="Artist"></a></header>', "", BASE)
    assert raw["logo"] == {"url": BASE + "/logo.png", "alt": "Artist"}
    assert raw["title"] is None and raw["title_reason"]
    raw = read_roles("", "@font-face{font-family:A}@font-face{font-family:B}", BASE)
    assert all(v["found"] is None and "ambiguous" in v["reason"] for v in raw["fonts"].values())
    for family in ("Unknown sans-serif", "Unknown serif", "Unknown display"):
        key, reason = font_choice(family)
        assert key and family in reason


@pytest.mark.parametrize("flag", ["--fresh", "--replace", "--orion", "--keep-design", "--family-colors", "--galleries-as-series", "--starter", "--collection", "--outline", "--contact-email"])
def test_look_only_incompatible_flags(flag):
    values = ["maker_studio"] if flag == "--starter" else ["x"] if flag in {"--collection", "--outline", "--contact-email"} else []
    with pytest.raises(SystemExit):
        cli.parse_args(["--site", "x", "--from", BASE, "--look-only", "--apply", flag, *values])


def test_historical_design_look_only_preview_is_read_only(db, tmp_path, monkeypatch):
    site, args, *_ = setup(db, tmp_path, monkeypatch)
    with use_site(site.id):
        config = ensure_site_config_row(db)
        config.identity_json = {**config.identity_json, 'page_design': 'classic'}
        db.commit()
    before = state(db)
    assert cli.main(args + ['--look-only']) == 0
    assert state(db) == before


def test_role_rules_win_variables_and_inline_style():
    css = ":root{--body-font-font-family:'Ubuntu';--heading-font-font-family:'Verdana'}body{font-family:var(--body-font-font-family)}h1{font-family:Georgia}"
    raw = read_roles('<html><body><header style="text-align:center"><h1 class="logo" style="font-family:Arial">Exact Case</h1></header><h1>Work</h1></body></html>', css, BASE)
    assert raw["fonts"]["primary"]["found"].strip("\"'") == "Ubuntu"
    assert raw["fonts"]["heading"]["found"] == "Georgia"
    assert raw["fonts"]["brand"]["found"] == "Arial"
    assert raw["roles"]["header"]["text-align"] == "center"
    assert raw["title"] == "Exact Case"
    transformed = read_roles('<header><h1 class="logo">SOURCE NAME</h1></header>', '.logo{text-transform:lowercase}', BASE)
    assert transformed["title"] == "source name" and "lowercase" in transformed["title_reason"]


@pytest.mark.parametrize("option", ["--fresh", "--replace"])
def test_failed_gate_preserves_new_look_proposal(db, tmp_path, monkeypatch, capsys, option):
    _site, args, _runs, fetcher, _saved = setup(db, tmp_path, monkeypatch)
    assert cli.main(args + ["--collection", "jewelry", "--apply"]) == 0
    capsys.readouterr()
    fetcher.bodies["/"] = fetcher.bodies["/"].replace("joyce robins gallery", "Different proposed title")
    before, media = state(db), snapshot(config.MEDIA_DIR)
    from app.services.site_import.apply import drawing
    def failed(**kw):
        raise RuntimeError("Synthetic checker failure")
    monkeypatch.setattr(drawing, "draw_picture_first", failed)
    assert cli.main(args + ["--collection", "jewelry", "--apply", option]) == 1
    assert "Synthetic checker failure" in capsys.readouterr().err
    assert state(db) == before and snapshot(config.MEDIA_DIR) == media


@pytest.mark.parametrize(("metadata", "expected", "source"), [
    ("<title>tHE Exact studio</title>", "tHE Exact studio", "page title"), ("", "mY STORE", "store name")])
def test_name_proposal_without_header_title(db, tmp_path, monkeypatch, metadata, expected, source):
    site, args, runs, fetcher, _ = setup(db, tmp_path, monkeypatch)
    cfg = db.scalar(select(SiteConfig).where(SiteConfig.site_id == site.id))
    cfg.identity_json = {**cfg.identity_json, "site_name": "mY STORE"}
    db.commit()
    fetcher.bodies["/"] = f'<html><head>{metadata}</head><body class="site-title"><header><nav>About</nav></header></body></html>'
    assert cli.main(args + ["--look-only"]) == 0
    title = next(i for i in json.loads((runs[-1] / "look-report.json").read_text())["items"] if i["item"] == "title")
    assert title["found"] == title["set"] == expected and source in title["reason"]


def test_header_image_resolves_to_existing_site_media(db, tmp_path, monkeypatch):
    site, args, runs, fetcher, _ = setup(db, tmp_path, monkeypatch)
    with use_site(site.id):
        logo = process_upload_db(db, request=MediaUploadFields(media_role="site_logo", status="published", title="Studio"),
                                 raw=png_bytes(), content_type="image/png")
    fetcher.bodies["/"] = fetcher.bodies["/"].replace('joyce robins gallery</a>', f'<img src="{logo["file_path"]}" alt="Ink mark"></a>')
    before = snapshot(config.MEDIA_DIR)
    assert cli.main(args + ["--look-only", "--apply"]) == 0
    assert snapshot(config.MEDIA_DIR) == before
    item = next(i for i in json.loads((runs[-1] / "look-report.json").read_text())["items"] if i["item"] == "logo")
    assert item["found"] == {"url": BASE + logo["file_path"], "alt": "Ink mark"}
    assert item["set"] == logo["file_key"] and "Matched existing" in item["reason"]
    cfg = db.scalar(select(SiteConfig).where(SiteConfig.site_id == site.id))
    assert cfg.identity_json["logo_media_key"] == logo["file_key"] and cfg.identity_json["logo_alt_text"] == "Ink mark"


def test_unmatched_logo_not_imported(db, tmp_path, monkeypatch):
    _site, args, runs, fetcher, _saved = setup(db, tmp_path, monkeypatch)
    fetcher.bodies["/"] = fetcher.bodies["/"].replace("joyce robins gallery</a>", '<img src="https://images.example/new-logo.png" alt="Studio logo"></a>')
    before = snapshot(config.MEDIA_DIR)
    def forbidden(*a, **kw):
        pytest.fail("look-only must not acquire logo bytes")
    monkeypatch.setattr(fetcher, "get_file", forbidden)
    assert cli.main(args + ["--look-only", "--apply"]) == 0
    assert snapshot(config.MEDIA_DIR) == before
    logo = next(item for item in json.loads((runs[-1] / "look-report.json").read_text())["items"] if item["item"] == "logo")
    assert logo["found"]["url"].endswith("new-logo.png") and "Unmatched" in logo["reason"]


def test_invalid_proposed_setting_refuses_atomically(db, tmp_path, monkeypatch):
    _site, args, _runs, _fetcher, _saved = setup(db, tmp_path, monkeypatch)
    from app.services.site_import import look
    monkeypatch.setattr(look, "font_choice", lambda value: ("unlisted string", "invalid synthetic proposal"))
    before, files = state(db), snapshot(config.MEDIA_DIR)
    # A value not in the catalogue must fail before even an uncommitted identity patch.
    assert cli.main(args + ["--look-only", "--apply"]) == 1
    assert state(db) == before and snapshot(config.MEDIA_DIR) == files


@pytest.mark.parametrize("target", ["/about", "/latest", "javascript:alert(1)", "/missing"])
def test_door_targets_and_unsafe_advice(target):
    bodies, assets, _ = look_source(split=False)
    for path in ("/?format=json", "/thanks?format=json"):
        bodies[path] = bodies[path].replace('/latest', target)
    plan = read_squarespace_site(BASE, ShopFetcher(bodies, assets), picture_first=True)
    spec = build_picture_first_spec(plan, collection="jewelry")
    doors = next(p for p in spec.pages if p.path == "/").content["sections"][0]["content"]["values"]["doors"]
    if target in {"/about", "/latest"}:
        assert doors[0]["action"]["href"] == ("/about" if target == "/about" else "/jewelry")
    else:
        assert len(doors) == 1
        assert any(target in json.dumps(r) and r["reason"].startswith("not moved:") for r in spec.not_moved)
