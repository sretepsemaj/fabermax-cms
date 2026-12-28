from __future__ import annotations

import json
import shutil
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.cms.demos.roofing import PAGES
from app.cms.demos.roofing.projects import project_studies
from app.cms.design_families import DESIGN_FAMILIES
from app.cms.starters.roofing import ROOFING
from app.models import Site
from app.services.site_demos.roofing.assets import write_assets
from app.services.site_demos.roofing.snapshot import demo_snapshot, write_snapshot


def test_demo_covers_every_recipe_with_original_content() -> None:
    pages = demo_snapshot()["pages"]["items"]
    assert {page["path"] for page in pages} == {recipe.path for recipe in ROOFING.pages}
    for page in pages:
        values = [section["content"]["values"] for section in page["content"]["sections"]]
        assert all(values)
        assert "..." not in json.dumps(values)


def test_demo_metadata_is_distinct_and_matches_each_page() -> None:
    pages = demo_snapshot()["pages"]["items"]
    assert len({page["seo_title"] for page in pages}) == len(pages)
    assert len({page["seo_description"] for page in pages}) == len(pages)
    for page in pages:
        assert page["seo_title"] == PAGES[page["path"]].seo_title
        assert 20 <= len(page["seo_title"]) <= 75
        assert 80 <= len(page["seo_description"]) <= 170


def test_generated_pages_have_titles_not_classic_section_headings() -> None:
    for page in demo_snapshot()['pages']['items']:
        assert page['title'].strip()
        assert all(s['settings'].get('heading_level') != 'h1' for s in page['content']['sections'])


def test_demo_scenes_are_opt_in_and_leave_the_guide_still() -> None:
    pages = {page["path"]: page for page in demo_snapshot()["pages"]["items"]}
    assert all(s.settings().get('transition') == 'scene' for s in ROOFING.pages[0].sections)
    assert all('transition' not in s['settings'] for s in pages['/']['content']['sections'])
    guide = pages["/guides/planning-a-roofing-enquiry"]
    assert all("transition" not in s["settings"] for s in guide["content"]["sections"])


def test_home_and_projects_use_the_reusable_editorial_gallery() -> None:
    pages = {page["path"]: page for page in demo_snapshot()["pages"]["items"]}
    galleries = [s for s in pages['/']['content']['sections'] if s['layout'] == 'slot_section.gallery_strip']
    assert len(galleries) == 1 and len(galleries[0]['content']['values']['photos']) == 3
    assert project_studies()['photos'][0]['title'] in json.dumps(pages['/projects']['content'])


def test_project_sample_values_are_independent() -> None:
    first = project_studies()
    first["photos"][0]["title"] = "A site owner's edit"
    assert project_studies()["photos"][0]["title"] == "A quieter silhouette."


def test_demo_snapshot_never_creates_a_database_site(db: Session) -> None:
    demo_snapshot()
    assert db.scalars(select(Site)).all() == []


def test_demo_contains_no_collection_or_live_contact_form() -> None:
    for page in demo_snapshot()["pages"]["items"]:
        assert page["template"] != "contact"
        for section in page["content"]["sections"]:
            assert all(slot["kind"] != "collection" for slot in section["content"]["slots"])


def test_deleting_demo_output_keeps_the_family_and_recreates_identically(tmp_path: Path) -> None:
    before_family = DESIGN_FAMILIES["trade_editorial"].model_dump()
    demo = tmp_path / "disposable"
    other = tmp_path / "unrelated.txt"
    other.write_text("keep")
    write_snapshot(demo / "snapshot")
    write_assets(demo / "public")
    before = {str(p.relative_to(demo)): p.read_bytes() for p in demo.rglob("*") if p.is_file()}
    shutil.rmtree(demo)
    assert other.read_text() == "keep"
    assert DESIGN_FAMILIES["trade_editorial"].model_dump() == before_family
    write_snapshot(demo / "snapshot")
    write_assets(demo / "public")
    after = {str(p.relative_to(demo)): p.read_bytes() for p in demo.rglob("*") if p.is_file()}
    assert after == before
