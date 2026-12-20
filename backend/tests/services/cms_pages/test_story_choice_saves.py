import pytest

from app.services.cms_pages.queries import get_public_page_by_path_db
from app.services.export.snapshot import build_export_snapshot_db
from app.services.site_config.commands import ensure_site_config_row
from tests.support.payloads.cms_pages import (
    ADMIN_PAGES_URL,
    create_page,
    sections_content,
)


@pytest.mark.parametrize("template", ["content", "contact"])
@pytest.mark.parametrize("design", ["classic", "picture_first"])
def test_story_choices_follow_publication_and_reset(db, operator_client, design, template):
    config = ensure_site_config_row(db)
    config.identity_json = {**config.identity_json, "page_design": design}
    db.commit()
    kept = {"variant": "photo_right", "anchor": "portrait"}
    first = {**kept, "picture_size": "half", "picture_side": "right", "words_align": "center",
             "words_size": "larger", "words_color": "#fbfbf9"}
    story = {"id": "portrait", "type": "slot_section", "layout": "slot_section.feature_split", "settings": first,
             "content": {"values": {"title": "Portrait", "story": "In the studio.",
                                    "photo": {"source": "path", "path": "/media/portrait.svg", "alt": "Portrait"}}}}
    content = {**sections_content(story), "picture_split": "half"}
    page = create_page(operator_client, {"path": "/studio", "title": "Studio", "template": template, "content": content})
    assert page["content"]["sections"][0]["settings"] == first
    url = f"{ADMIN_PAGES_URL}/{page['id']}"
    for chosen in (first, {"picture_size": "larger", "picture_side": "left"}, {"picture_side": "left"},
                   {"words_size": "normal"}, {"words_align": "left"}, {"words_color": "#abcdef"}, {}):
        expected = {**kept, **chosen}
        content["sections"][0]["settings"] = expected
        saved = operator_client.patch(url, json={"content": content, "published": True})
        assert saved.status_code == 200, saved.text
        db.expire_all()
        admin = operator_client.get(url).json()["data"]["page"]
        public = get_public_page_by_path_db(db, "/studio")
        assert public is not None
        exported = next(p for p in build_export_snapshot_db(db)["pages"] if p["path"] == "/studio")
        for representation in (saved.json()["data"]["page"], admin, public, exported):
            assert representation["content"]["sections"][0]["settings"] == expected
            assert representation["content"]["picture_split"] == "half"
    for key in ("picture_size", "picture_side", "words_align", "words_color", "words_size"):
        content["sections"][0]["settings"] = {**kept, key: None}
        assert operator_client.patch(url, json={"content": content}).status_code == 422
        assert operator_client.get(url).json()["data"]["page"]["content"]["sections"][0]["settings"] == kept
