"""Strict collection navigation, without changing Classic defaults."""
import pytest
from pydantic import ValidationError

from app.schemas.page_content.media import MediaPageContent


@pytest.mark.parametrize("link", [
    {"label": "Bad", "href": href} for href in ["javascript:alert(1)", "data:text/html,test", "mailto:a@example.test",
        "//outside.example/work", "ftp://outside.example/work", "/../notes", "/\\outside.example", "https://"]
] + [{"label": " ", "href": "/notes"}, {"href": "/notes"}, {"label": "Notes"},
     {"label": "Notes", "href": "/notes", "onclick": "alert(1)"}])
def test_unsafe_or_incomplete_header_links_are_refused(link):
    with pytest.raises(ValidationError):
        MediaPageContent.model_validate({"page_header": {"links": [link]}})


def test_default_and_classic_links_are_not_repurposed():
    assert MediaPageContent().model_dump()["page_header"] == {"eyebrow": "", "heading": "Gallery", "intro": ""}
    content = MediaPageContent.model_validate({"links": [{"label": "Classic", "url": "https://example.test/"}],
        "page_header": {"links": [{"label": " Notes ", "href": " /notes "}]}}).model_dump()
    assert content["links"][0]["target_type"] == "external_url"
    assert content["page_header"]["links"] == [{"label": "Notes", "href": "/notes"}]


def test_links_intro_and_title_visibility_persist_through_page_service(admin_client):
    content = {"show_page_header": False, "page_header": {"heading": "Collection", "intro": "Own words",
        "links": [{"label": "Resource", "href": "https://outside.example/?a=1&b=2"}, {"label": "Document", "href": "/media/notes.pdf"}]}}
    response = admin_client.post("/api/admin/v1/pages", json={"title": "Collection", "path": "/work", "template": "media", "content": content})
    assert response.status_code == 201, response.text
    identifier = response.json()["data"]["page"]["id"]
    response = admin_client.get(f"/api/admin/v1/pages/{identifier}")
    saved = response.json()["data"]["page"]["content"]
    assert saved["page_header"]["links"] == content["page_header"]["links"]
    assert saved["page_header"]["intro"] == "Own words" and saved["show_page_header"] is False
