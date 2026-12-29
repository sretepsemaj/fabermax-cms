from __future__ import annotations

from dataclasses import replace
from unittest.mock import patch

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.cms.design_families import DESIGN_FAMILIES
from app.cms.starters import STARTERS, PageRecipe, RecipeSection, SiteStarter
from app.models import CmsPage, FooterSettings, HeaderNavSettings, Site, SiteConfig
from app.schemas.footer import FooterReplace
from app.schemas.site_config import SiteConfigUpdate
from app.services.errors import DomainError
from app.services.footer.commands import replace_footer
from app.services.footer.queries import get_footer
from app.services.header_nav.queries import get_header_nav
from app.services.site_config.commands import update_site_config
from app.services.site_config.queries import get_site_config
from app.services.site_starters.apply import apply_starter_db, plan_starter_db
from app.services.sites.context import active_site_id, use_site
from tests.support.helpers.sites import TwoSiteOwners
from tests.support.payloads.cms_pages import seed_page_row

ROOFING = STARTERS["roofing"]


def test_design_plan_creates_no_settings_or_pages(db: Session) -> None:
    site_id = active_site_id(db)
    with use_site(site_id):
        report = plan_starter_db(db, ROOFING, apply_design=True)
    assert "footer.layout_preset" in report.design_changes
    for model in (SiteConfig, HeaderNavSettings, FooterSettings, CmsPage):
        assert db.scalars(select(model)).all() == []


def test_design_plan_does_not_create_a_default_site(db: Session) -> None:
    plan_starter_db(db, ROOFING, apply_design=True)
    assert db.scalars(select(Site)).all() == []


def test_apply_design_sets_coordinated_shell_and_unpublished_pages(db: Session) -> None:
    report = apply_starter_db(db, ROOFING, apply_design=True)
    assert get_footer(db).layout_preset == "columns_v2"
    assert get_header_nav(db).nav_font_weight == "medium"
    assert get_site_config(db).theme.radius == DESIGN_FAMILIES["trade_editorial"].theme.radius
    assert len(report.created) == len(ROOFING.pages)
    assert all(not p.published for p in db.scalars(select(CmsPage)))


def test_starter_keeps_scene_choices_with_page_recipes(db: Session) -> None:
    apply_starter_db(db, ROOFING)
    home = db.scalar(select(CmsPage).where(CmsPage.path == "/"))
    assert home is not None and home.content_json is not None
    assert all(s.settings().get('transition') == 'scene' for s in ROOFING.pages[0].sections)
    assert all('transition' not in s['settings'] for s in home.content_json['sections'])


def test_applying_pages_alone_keeps_existing_design(db: Session) -> None:
    before = get_site_config(db).theme
    apply_starter_db(db, ROOFING)
    assert get_site_config(db).theme == before
    assert get_footer(db).layout_preset == "brand-links-copyright"


def test_design_requires_confirmation_on_existing_site(db: Session) -> None:
    seed_page_row(db, "/about")
    with pytest.raises(DomainError, match="already has pages"):
        apply_starter_db(db, ROOFING, apply_design=True)
    assert get_footer(db).layout_preset == "brand-links-copyright"


def test_design_confirmation_keeps_existing_page_content(db: Session) -> None:
    content = {"schema": "page.sections.v1", "sections": []}
    seed_page_row(db, "/about", content_json=content)
    report = apply_starter_db(db, ROOFING, apply_design=True, replace_design=True)
    assert "/about" in report.kept
    page = db.scalar(select(CmsPage).where(CmsPage.path == "/about"))
    assert page is not None and page.content_json == content


def test_design_preserves_identity_footer_content_and_seo(db: Session) -> None:
    update_site_config(db, SiteConfigUpdate.model_validate({
        "identity": {"site_name": "Owner name"}, "seo_defaults": {"description": "Owner description"},
    }))
    replace_footer(db, FooterReplace.model_validate({"content": {
        "tagline": "Owner tagline", "custom_links": [{"id": "privacy", "label": "Privacy", "href": "/privacy"}],
    }}))
    before_footer = get_footer(db).content
    before_config = get_site_config(db)
    apply_starter_db(db, ROOFING, apply_design=True)
    after = get_site_config(db)
    assert after.identity == before_config.identity
    assert after.seo_defaults == before_config.seo_defaults
    assert get_footer(db).content == before_footer


def test_applying_identical_design_twice_needs_no_replacement(db: Session) -> None:
    apply_starter_db(db, ROOFING, apply_design=True)
    report = apply_starter_db(db, ROOFING, apply_design=True)
    assert report.design_changes == []
    assert report.created == []


def test_failed_page_creation_rolls_back_entire_design(db: Session) -> None:
    site_id = active_site_id(db)
    with (
        use_site(site_id),
        patch("app.services.site_starters.apply.create_admin_page_db", side_effect=RuntimeError("failed")),
        pytest.raises(RuntimeError, match="failed"),
    ):
        apply_starter_db(db, ROOFING, apply_design=True)
    for model in (SiteConfig, HeaderNavSettings, FooterSettings, CmsPage):
        assert db.scalars(select(model)).all() == []


def test_late_failure_rolls_back_new_pages_and_design(db: Session) -> None:
    site_id = active_site_id(db)
    with (
        use_site(site_id),
        patch("app.services.site_starters.apply.set_style_guide", side_effect=RuntimeError("failed")),
        pytest.raises(RuntimeError, match="failed"),
    ):
        apply_starter_db(db, ROOFING, apply_design=True)
    for model in (SiteConfig, HeaderNavSettings, FooterSettings, CmsPage):
        assert db.scalars(select(model)).all() == []


def test_invalid_recipe_is_refused_before_design_changes(db: Session) -> None:
    invalid = replace(ROOFING, pages=(PageRecipe("Bad", "/", "home", (RecipeSection("missing", "missing"),)),))
    with pytest.raises(DomainError, match="invalid recipe"):
        apply_starter_db(db, invalid, apply_design=True)
    assert get_footer(db).layout_preset == "brand-links-copyright"


def test_family_changes_do_not_reach_another_site(db: Session, sites: TwoSiteOwners) -> None:
    with use_site(sites.customer.site.id):
        before = get_site_config(db)
        footer = get_footer(db)
    with use_site(sites.landing.site.id):
        apply_starter_db(db, ROOFING, apply_design=True, replace_design=True)
    with use_site(sites.customer.site.id):
        assert get_site_config(db) == before
        assert get_footer(db) == footer


def test_the_jeweler_style_fills_its_frames(db: Session) -> None:
    apply_starter_db(db, STARTERS["gallery_jeweler"], apply_design=True)

    scale = get_site_config(db).theme.scale
    assert scale is not None and scale.pictures == "filled"


def test_a_style_without_a_pictures_choice_keeps_the_sites(db: Session) -> None:
    update_site_config(db, SiteConfigUpdate.model_validate({"theme": {"scale": {"pictures": "filled"}}}))

    apply_starter_db(db, _without_pictures(STARTERS["gallery_jeweler"]), apply_design=True, replace_design=True)

    scale = get_site_config(db).theme.scale
    assert scale is not None and scale.pictures == "filled"


def test_the_gallery_flow_style_closes_its_pages_in_the_pages_colors(db: Session) -> None:
    apply_starter_db(db, STARTERS["gallery_flow"], apply_design=True)

    colors = get_site_config(db).theme.colors
    assert colors is not None and colors.footer is not None and colors.page is not None
    assert (colors.footer.bg, colors.footer.text) == (colors.page.bg, colors.page.text)
    assert get_footer(db).show_top_border is True


def test_a_style_without_a_footer_tone_keeps_the_familys_band(db: Session) -> None:
    apply_starter_db(db, STARTERS["gallery_jeweler"], apply_design=True)

    colors = get_site_config(db).theme.colors
    assert colors is not None and colors.footer is not None and colors.page is not None
    assert colors.footer.bg != colors.page.bg


def _without_pictures(starter: SiteStarter) -> SiteStarter:
    assert starter.look is not None
    return replace(starter, look=replace(starter.look, pictures=None))


def test_a_styles_pace_sets_how_much_the_site_moves(db: Session) -> None:
    assert STARTERS["gallery_jeweler"].look is not None
    calm = replace(STARTERS["gallery_jeweler"], look=replace(STARTERS["gallery_jeweler"].look, pace="subtle"))

    apply_starter_db(db, calm, apply_design=True)

    scale = get_site_config(db).theme.scale
    assert scale is not None and scale.motion == "subtle"
