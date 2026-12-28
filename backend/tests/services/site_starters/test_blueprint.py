from __future__ import annotations

import json

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.cms.design_families import DESIGN_FAMILIES
from app.cms.starters import STARTERS
from app.models import CmsPage
from app.schemas.footer import FooterReplace
from app.schemas.site_config import SiteConfigUpdate
from app.services.cms_pages.commands import delete_admin_page_db
from app.services.footer.commands import replace_footer
from app.services.footer.queries import get_footer
from app.services.header_nav.queries import get_header_nav
from app.services.site_config.commands import update_site_config
from app.services.site_config.queries import get_site_config
from app.services.site_starters.apply import apply_starter_db
from app.services.site_starters.catalog import starter_catalog
from tests.support.payloads.section_builder import seed_piece

STARTER = STARTERS["blueprint_one_page"]


def test_blueprint_creates_a_draft_from_builtin_sections(db: Session) -> None:
    apply_starter_db(db, STARTER, apply_design=True)
    page = db.scalar(select(CmsPage))
    assert page is not None and not page.published and page.content_json is not None
    assert [s["layout"] for s in page.content_json["sections"]] == ['slot_section.gallery_strip', 'slot_section.call_to_action']
    assert all(s["layout"] != "slot_section.custom" for s in page.content_json["sections"])


def test_blueprint_saves_a_coordinated_shell(db: Session) -> None:
    apply_starter_db(db, STARTER, apply_design=True)
    assert get_header_nav(db).layout_preset == "brand_action"
    assert get_footer(db).layout_preset == "brand_navigation"
    assert get_site_config(db).theme.radius == DESIGN_FAMILIES["blueprint"].theme.radius


def test_blueprint_keeps_business_identity_and_footer_content(db: Session) -> None:
    logo = seed_piece(db)
    update_site_config(db, SiteConfigUpdate.model_validate({"identity": {"site_name": "Another business", "logo_media_key": logo.file_key}, "seo_defaults": {"title": "Owner title"}}))
    replace_footer(db, FooterReplace.model_validate({"content": {"tagline": "The owner's own words"}}))
    before = get_site_config(db)
    footer = get_footer(db).content
    apply_starter_db(db, STARTER, apply_design=True)
    assert get_site_config(db).identity == before.identity
    assert get_site_config(db).seo_defaults == before.seo_defaults
    assert get_footer(db).content == footer


def test_blueprint_does_not_disable_existing_custom_footer_links(db: Session) -> None:
    replace_footer(db, FooterReplace.model_validate({"show_custom_links": True, "content": {
        "custom_links": [{"id": "privacy", "label": "Privacy", "href": "/privacy"}],
    }}))
    apply_starter_db(db, STARTER, apply_design=True)
    assert get_footer(db).show_custom_links is True


def test_blueprint_is_repeatable_without_overwriting(db: Session) -> None:
    apply_starter_db(db, STARTER, apply_design=True)
    second = apply_starter_db(db, STARTER, apply_design=True)
    assert second.created == [] and second.design_changes == [] and second.kept == ["/"]


def test_blueprint_anchors_and_menu_labels_are_recipe_data(db: Session) -> None:
    apply_starter_db(db, STARTER)
    page = db.scalar(select(CmsPage))
    assert page is not None and page.content_json is not None
    assert all('anchor' not in s['settings'] for s in page.content_json['sections'])
    assert [(s.anchor, s.nav_label) for s in STARTER.pages[0].sections if s.anchor] == [
        ("services", "Services"), ("work", "Work"), ("approach", "Approach"), ("enquiry", "Enquiry information"),
    ]


def test_deleting_the_sample_page_does_not_delete_its_design(db: Session) -> None:
    before = DESIGN_FAMILIES["blueprint"].model_dump()
    apply_starter_db(db, STARTER, apply_design=True)
    page = db.scalar(select(CmsPage))
    assert page is not None
    delete_admin_page_db(db, page)
    assert DESIGN_FAMILIES["blueprint"].model_dump() == before
    assert apply_starter_db(db, STARTER, apply_design=True).created == ["/"]


def test_blueprint_catalog_has_no_customer_material() -> None:
    card = next(item for item in starter_catalog() if item["key"] == STARTER.key)
    assert card["family"]["label"] == "Blueprint" and card["family"]["version"] == 1
    assert "identity" not in card["family"] and "content" not in card["family"]["footer"]
    encoded = json.dumps(card).lower()
    for forbidden in ("rocky mountain", "rockymountainrfg", "new mexico", "roofline studio", "/source-media/", "logo_media_key"):
        assert forbidden not in encoded
