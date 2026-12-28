from __future__ import annotations

from pathlib import Path

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import CmsPage
from app.schemas.site_import import ImportPlan
from app.services.sites.commands import create_site
from app.utils.scripts import import_squarespace
from app.utils.scripts.import_squarespace import main
from tests.support.helpers.site_import import BASE, FixtureFetcher


@pytest.fixture
def fixture_site(monkeypatch: pytest.MonkeyPatch) -> None:
    """The made-up Squarespace site instead of the internet."""
    monkeypatch.setattr(import_squarespace, "HttpFetcher", lambda _raw_dir, **_kwargs: FixtureFetcher())


def _plan_path(out: str) -> Path:
    return Path(next(line for line in out.splitlines() if line.startswith("Plan saved to ")).removeprefix("Plan saved to "))


def test_import_preview_needs_an_existing_site(db: Session, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["--site", "nobody", "--from", BASE]) == 1
    assert "nobody" in capsys.readouterr().err


def test_import_preview_prints_the_summary_and_changes_nothing(
    db: Session, fixture_site: None, capsys: pytest.CaptureFixture[str]
) -> None:
    create_site(db, name="Joyce Robins")

    assert main(["--site", "joyce-robins", "--from", BASE, '--collection', 'jewelry']) == 0

    out = capsys.readouterr().out
    assert '/jewelry/rings' in out
    assert "Nothing was changed on the site." in out


def test_import_preview_saves_the_plan_under_the_site(
    db: Session, fixture_site: None, capsys: pytest.CaptureFixture[str]
) -> None:
    site = create_site(db, name="Joyce Robins")
    main(["--site", "joyce-robins", "--from", BASE, '--collection', 'jewelry'])

    path = _plan_path(capsys.readouterr().out)

    assert site.public_id in path.parts
    assert ImportPlan.model_validate_json(path.read_text()).site_title == "Studio Example"


def test_import_preview_reports_a_site_it_cannot_read(
    db: Session, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    create_site(db, name="Joyce Robins")
    monkeypatch.setattr(import_squarespace, "HttpFetcher", lambda _raw_dir, **_kwargs: FixtureFetcher(overrides={"/sitemap.xml": "<oops"}))

    assert main(["--site", "joyce-robins", "--from", BASE]) == 1
    assert "Could not read" in capsys.readouterr().err


def test_import_preview_lists_the_pages_faber_max_would_make(
    db: Session, fixture_site: None, capsys: pytest.CaptureFixture[str]
) -> None:
    create_site(db, name="Joyce Robins")

    main(["--site", "joyce-robins", "--from", BASE, '--collection', 'jewelry'])

    out = capsys.readouterr().out
    assert 'In FaberMax:' in out and '/jewelry/rings' in out and '/contact' in out
    assert "Add --apply to import it." in out
    assert db.execute(select(CmsPage.id)).first() is None


def test_import_apply_creates_the_pages(db: Session, fixture_site: None, capsys: pytest.CaptureFixture[str]) -> None:
    create_site(db, name="Joyce Robins")

    assert main(["--site", "joyce-robins", "--from", BASE, '--collection', 'jewelry', "--apply", "--contact-email", "hello@studio.example"]) == 0

    assert 'Created /jewelry/rings (Rings)' in capsys.readouterr().out
    assert db.execute(select(CmsPage.path).where(CmsPage.path == '/jewelry/rings')).scalar_one() == '/jewelry/rings'


def test_import_apply_twice_is_refused(db: Session, fixture_site: None, capsys: pytest.CaptureFixture[str]) -> None:
    create_site(db, name="Joyce Robins")
    args = ['--site', 'joyce-robins', '--from', BASE, '--apply', '--collection', 'jewelry']
    assert main(args) == 0
    assert main(args) == 1
    assert "Refused" in capsys.readouterr().err


def test_import_apply_with_replace_imports_again(
    db: Session, fixture_site: None, capsys: pytest.CaptureFixture[str]
) -> None:
    create_site(db, name="Joyce Robins")
    args = ['--site', 'joyce-robins', '--from', BASE, '--apply', '--collection', 'jewelry']
    assert main(args) == 0
    assert main([*args, '--replace']) == 0
    assert "images from the earlier import" in capsys.readouterr().out


def test_import_needs_a_site_address_or_a_folder(db: Session) -> None:
    with pytest.raises(SystemExit):
        main(["--site", "joyce-robins"])


def test_import_from_a_folder_makes_a_series_page_per_folder(
    db: Session, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    from PIL import Image

    create_site(db, name="Wendy Foster")
    series = tmp_path / "work" / "Unspoken_Series"
    series.mkdir(parents=True)
    Image.new("RGB", (40, 40), "gray").save(series / "Fate30x30_1780.jpeg")

    assert main([
        "--site", "wendy-foster", "--folder", str(tmp_path / "work"), "--starter", "maker_studio",
        "--collection", "gallery", "--collection-label", "Series", "--apply",
    ]) == 0

    assert "Created /gallery/unspoken (Unspoken)" in capsys.readouterr().out


def _header_layout(db: Session, site_name: str) -> str:
    from app.models import HeaderNavSettings, Site

    site = db.execute(select(Site).where(Site.name == site_name)).scalar_one()
    header = db.execute(select(HeaderNavSettings).where(HeaderNavSettings.site_id == site.id)).scalar_one_or_none()
    return header.layout_preset if header else "default"


def test_source_look_precedes_starter_family(
    db: Session, fixture_site: None, capsys: pytest.CaptureFixture[str]
) -> None:
    create_site(db, name="Joyce Robins")

    assert main(["--site", "joyce-robins", "--from", BASE, "--starter", "gallery_jeweler", "--collection", "jewelry", "--apply"]) == 0

    out = capsys.readouterr().out
    assert 'Old site look applied' in out and 'Design:' not in out
    assert "Old links:" in out
    db.expire_all()
    assert _header_layout(db, 'Joyce Robins') == 'logo-site-inline-split'


def test_keep_design_leaves_the_sites_look(db: Session, fixture_site: None, capsys: pytest.CaptureFixture[str]) -> None:
    create_site(db, name="Joyce Robins")

    main(["--site", "joyce-robins", "--from", BASE, "--starter", "gallery_jeweler", "--collection", "jewelry", "--apply", "--keep-design"])

    assert "Design:" not in capsys.readouterr().out
    db.expire_all()
    assert _header_layout(db, "Joyce Robins") != "logo-site-center-links-below-center"


def _palette(db: Session, site_name: str) -> dict | None:
    from app.models import Site, SiteConfig

    site = db.execute(select(Site).where(Site.name == site_name)).scalar_one()
    config = db.execute(select(SiteConfig).where(SiteConfig.site_id == site.id)).scalar_one_or_none()
    return ((config.theme_json or {}).get("colors") or {}).get("palette") if config else None


def test_one_command_dresses_the_site_in_the_old_sites_colors(
    db: Session, fixture_site: None, capsys: pytest.CaptureFixture[str]
) -> None:
    create_site(db, name="Joyce Robins")

    main(["--site", "joyce-robins", "--from", BASE, "--starter", "gallery_jeweler", "--collection", "jewelry", "--apply"])

    assert 'Old site look applied' in capsys.readouterr().out
    db.expire_all()
    palette = _palette(db, "Joyce Robins")
    assert palette is not None
    assert (palette["source"], palette["background"], palette["brand"]) == ("old_site", "#fffdf8", "#1f4e5f")


def test_family_colors_flag_does_not_activate_a_legacy_starter_import(
    db: Session, fixture_site: None, capsys: pytest.CaptureFixture[str]
) -> None:
    create_site(db, name="Joyce Robins")

    main([
        "--site", "joyce-robins", "--from", BASE, "--starter", "gallery_jeweler", "--collection", "jewelry",
        "--apply", "--family-colors",
    ])

    assert 'Old site look applied' in capsys.readouterr().out
    db.expire_all()
    palette = _palette(db, 'Joyce Robins')
    assert palette and palette['source'] == 'old_site'


def test_the_preview_shows_the_old_sites_colors_and_their_palette(
    db: Session, fixture_site: None, capsys: pytest.CaptureFixture[str]
) -> None:
    create_site(db, name="Joyce Robins")

    main(["--site", "joyce-robins", "--from", BASE, "--starter", "gallery_jeweler", "--collection", "jewelry"])

    out = capsys.readouterr().out
    assert 'Old site look' in out
    assert '"brand": "#1f4e5f"' in out
