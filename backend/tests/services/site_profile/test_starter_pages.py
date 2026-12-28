from __future__ import annotations

from typing import Any

from sqlalchemy.orm import Session

from app.cms.templates import _registry as template_registry
from app.models import CmsPage
from app.services.site_profile._site_profile_types import site_profile_type_pages
from app.services.site_profile._starter_pages import (
    sync_starter_pages_for_site_profile_type,
)
from tests.support.payloads.cms_pages import seed_page_row

SITE_TYPE = "food_service"  # its starter pages include a media gallery and a contact page

EDITED_CONTENT = {
    "schema": "page.sections.v1",
    "sections": [{"id": "sec_intro", "type": "rich_text", "layout": "default", "content": {"body": "Our story"}}],
}
# Sectioned content that fits every sectioned template.
EDITED_EMPTY_SECTIONS = {"schema": "page.sections.v1", "sections": []}


def _starter_path(template: str) -> str:
    return next(page.path for page in site_profile_type_pages(SITE_TYPE) if page.template == template)


def _default(template: str) -> dict[str, Any]:
    definition = template_registry.get_template(template)
    assert definition is not None
    return definition.get_default_content()


def _sync_and_reload(db: Session, page: CmsPage) -> tuple[str, dict[str, Any] | None]:
    sync_starter_pages_for_site_profile_type(db, site_profile_type_key=SITE_TYPE)
    db.expire_all()
    stored = db.get(CmsPage, page.id)
    assert stored is not None
    return stored.template, stored.content_json


def test_untouched_page_switches_family_with_new_default(db: Session) -> None:
    page = seed_page_row(db, _starter_path("media"), title="Gallery", content_json=_default("content"))
    # A one-part media landing is drawable when it owns a published category.
    category = seed_page_row(db, page.path + '/studies', template='media', content_json=_default('media'))
    category.nav_parent_id = page.id
    category.published = True
    db.commit()

    template, content = _sync_and_reload(db, page)

    assert (template, content) == ("media", _default("media"))


def test_edited_page_keeps_its_template_rather_than_lose_content_across_families(db: Session) -> None:
    page = seed_page_row(db, _starter_path("media"), title="Gallery", content_json=EDITED_CONTENT)

    template, content = _sync_and_reload(db, page)

    assert (template, content) == ("content", EDITED_CONTENT)


def test_edited_page_keeps_its_template_when_content_does_not_fit(db: Session) -> None:
    # rich_text is not a contact section, so carrying it over would be rejected.
    page = seed_page_row(db, _starter_path("contact"), title="Contact", content_json=EDITED_CONTENT)

    template, content = _sync_and_reload(db, page)

    assert (template, content) == ("content", EDITED_CONTENT)


def test_edited_page_switches_and_keeps_content_that_fits(db: Session) -> None:
    page = seed_page_row(db, _starter_path("contact"), title="Contact", content_json=EDITED_EMPTY_SECTIONS)

    template, content = _sync_and_reload(db, page)

    assert (template, content) == ("contact", {**EDITED_EMPTY_SECTIONS, "show_page_header": True})


def test_sync_updates_title_and_menu_even_when_template_is_kept(db: Session) -> None:
    page = seed_page_row(db, _starter_path("contact"), title="Old title", content_json=EDITED_CONTENT)

    sync_starter_pages_for_site_profile_type(db, site_profile_type_key=SITE_TYPE)

    db.expire_all()
    stored = db.get(CmsPage, page.id)
    assert stored is not None
    assert stored.title != "Old title"
    assert stored.show_in_nav is True
