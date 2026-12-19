import pytest

from app.models import CmsPage
from app.schemas.cms_pages import CmsPageCreate, CmsPageUpdate
from app.services.cms_pages.commands import create_admin_page_db, update_admin_page_db
from app.services.cms_pages.queries import get_public_page_by_path_db
from app.services.site_config.commands import ensure_site_config_row
from tests.support.payloads.cms_pages import ADMIN_PAGES_URL, sections_content


@pytest.mark.parametrize("template", ["content", "contact"])
@pytest.mark.parametrize("design", ["classic", "picture_first"])
def test_saved_story_split_survives_metadata_and_full_resubmission(db, operator_client, template, design):
    config = ensure_site_config_row(db)
    config.identity_json = {**config.identity_json, "page_design": design}
    db.commit()
    page = create_admin_page_db(db, CmsPageCreate(template=template, path="/studio", title="Studio",
                                                  published=True, content=sections_content(), nav_label=None,
                                                  seo_title=None, seo_description=None))
    row = db.get(CmsPage, page["id"])
    assert row is not None
    url = f"{ADMIN_PAGES_URL}/{row.id}"
    for choice in ({}, {"picture_split": "half"}, {"picture_split": "picture_larger"}):
        expected = {**sections_content(), "show_page_header": True, **choice}
        if choice:
            response = operator_client.patch(url, json={"content": expected})
            assert response.status_code == 200, response.text
        db.refresh(row)
        assert row.content_json == expected
        assert update_admin_page_db(db, row, CmsPageUpdate(title="Edited"))["content"] == expected
        loaded = operator_client.get(url).json()["data"]["page"]["content"]
        assert loaded == expected
        response = operator_client.patch(url, json={"content": loaded})
        assert response.status_code == 200, response.text
        assert response.json()["data"]["page"]["content"] == expected
        public = get_public_page_by_path_db(db, "/studio")
        assert public is not None and public["content"] == expected

    for bad in (None, "equal", False, {}, ["half"]):
        response = operator_client.patch(url, json={"content": {**sections_content(), "picture_split": bad}})
        assert response.status_code == 422
        db.refresh(row)
        assert row.content_json and row.content_json["picture_split"] == "picture_larger"

    other_story = "contact" if template == "content" else "content"
    assert update_admin_page_db(db, row, CmsPageUpdate(template=other_story))["content"]["picture_split"] == "picture_larger"
    home = update_admin_page_db(db, row, CmsPageUpdate(template="home", path="/"))
    assert home["content"] == sections_content()
