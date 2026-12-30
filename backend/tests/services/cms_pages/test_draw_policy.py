"""DES-ALL-3: raw service writes and real HTTP writes on disposable databases."""
import json
from copy import deepcopy
from pathlib import Path

import pytest

from app.cms.picture_first_draws import DRAWS
from app.models import CmsPage
from app.schemas.cms_pages import CmsPageCreate, CmsPageUpdate
from app.services.cms_pages.commands import (
    build_page_row_db,
    create_admin_page_db,
    update_admin_page_db,
)
from app.services.cms_pages.errors import CmsPageError
from app.services.site_config.commands import ensure_site_config_row
from app.services.sites.context import use_site
from tests.support.payloads.cms_pages import (
    create_page,
    page_payload,
    sections_content,
    seed_page_row,
)

ROOT = Path(__file__).resolve().parents[4]
URL = "/api/admin/v1/pages"
PHOTO = {"source": "path", "path": "/media/photo.webp", "alt": "Photo"}
LINK = {"label": "Work", "href": "/work", "target_type": "external_url", "page_id": None}


def design(db, value="picture_first"):
    config = ensure_site_config_row(db)
    config.identity_json = {**config.identity_json, "page_design": value}
    db.commit()


def slot(layout, values=None, id="section"):
    return {"id": id, "type": "slot_section", "layout": f"slot_section.{layout}", "content": {"values": values or {}}}


def payload(template="content", *sections):
    data = page_payload("/" if template == "home" else "/work/pictures" if template == "media" else "/words", template=template)
    data["content"] = {"show_page_header": False, "page_header": {"heading": "Gallery", "intro": "Words"}} if template == "media" else sections_content(*sections)
    return data


def test_exact_parity_and_policy_consumption():
    original = ROOT / "frontend/src/site/draws.json"
    assert original.read_bytes() == (ROOT / "backend/app/cms/picture_first_draws.json").read_bytes()
    assert DRAWS == json.loads(original.read_bytes())
    assert "from '../draws.ts'" in (original.parent / "read/sections.ts").read_text()
    assert "from './draws.ts'" in (original.parent / "route.ts").read_text()


BAD = [
    ("home", slot("feature_split", {"title": "Old", "story": "Words", "photo": PHOTO}), "layout"),
    ("home", slot("scroll_collection", {"pieces": {"collection": "work"}}), "layout"),
    ("content", slot("hero", {"title": "Opening"}), "layout"),
    ("contact", slot("hero", {"title": "Opening"}), "layout"),
    ("content", slot("text", {"body": "Words", "unknown_before_compile": "Cannot be dropped"}), "unknown_before_compile"),
    ("content", slot("text", {"body": "Words", "eyebrow": "Ignored"}), "eyebrow"),
    ("content", slot("faq", {"title": "Ignored", "questions": []}), "title"),
    ("contact", slot("picture_scenes", {"intro": "Ignored", "sections": []}), "intro"),
    ("content", slot("link_list", {"title": "Links", "links": [{"link": LINK, "note": "Ignored"}]}), "note"),
    ("content", slot("feature_split", {"photo": {**PHOTO, "shape": "square"}}), "shape"),
    ("contact", slot("contact_visit", {"photo": {**PHOTO, "link": LINK}}), "link"),
    ("contact", slot("contact_visit", {"socials": [{"link": {**LINK, "ignored": "No"}}]}), "ignored"),
    ("home", slot("gallery_strip", {"title": "Ignored", "photos": []}), "title"),
    ("home", slot("gallery_strip", {"photos": [{"photo": PHOTO, "caption": "Ignored"}]}), "caption"),
    ("home", slot("gallery_strip", {"photos": [{"photo": PHOTO, "link": LINK}]}), "link"),
    ("home", slot("call_to_action", {"action": LINK, "text": "Ignored"}), "text"),
    ("home", slot("call_to_action", {"action": LINK, "second_action": LINK}), "second_action"),
    ("home", slot("call_to_action", {"action": {**LINK, "href": "https://example.test"}}), "href"),
]


@pytest.mark.parametrize("template,section,field", BAD)
def test_raw_refusals_build_create_http_and_atomic_update(db, operator_client, template, section, field):
    design(db)
    bad = payload(template, section)
    before = deepcopy(bad)
    for service in [build_page_row_db, create_admin_page_db]:
        with pytest.raises(CmsPageError, match=f"Section 1.*{field}"):
            service(db, CmsPageCreate(**bad))
    response = operator_client.post(URL, json=bad)
    assert response.status_code == 422, response.text
    assert "Section 1" in response.json()["error"]["message"]
    assert field in response.json()["error"]["message"]
    row = seed_page_row(db, bad["path"], template=template, content_json=sections_content())
    original = deepcopy(row.content_json)
    title, path = row.title, row.path
    with pytest.raises(CmsPageError):
        update_admin_page_db(db, row, CmsPageUpdate(title="Not changed", content=bad["content"]))
    assert (row.title, row.path, row.content_json) == (title, path, original)
    response = operator_client.patch(f"{URL}/{row.id}", json={"title": "Not changed", "content": bad["content"]})
    assert response.status_code == 422
    assert operator_client.get(f"{URL}/{row.id}").json()["data"]["page"]["title"] == title
    assert bad == before


@pytest.mark.parametrize("template", ["home", "content", "contact", "media"])
def test_allowed_empty_defaults_and_metadata(db, operator_client, template):
    design(db)
    sections = [slot("gallery_strip", {"photos": [{"photo": PHOTO, "title": "Name", "label": "Label"}]}), slot("call_to_action", {"action": LINK}, "link")] if template == "home" else [slot("contact_visit", {}), slot("text", {"body": "Words"}, "text")]
    page = create_page(operator_client, payload(template, *sections))
    assert operator_client.patch(f"{URL}/{page['id']}", json={"title": "Metadata"}).status_code == 200
    assert operator_client.patch(f"{URL}/{page['id']}", json={"content": page["content"]}).status_code == 200
    response = operator_client.patch(f"{URL}/{page['id']}", json={"content": {}})
    assert response.status_code == 200, response.text
    if template != "media":
        assert response.json()["data"]["page"]["content"]["sections"] == []


def test_empty_undrawn_values_and_media_defaults(db, operator_client):
    design(db)
    data = payload("home", slot("call_to_action", {"title": "", "text": None, "action": LINK}))
    assert operator_client.post(URL, json=data).status_code == 201
    media = payload("media")
    for field, value in [("page_header", {"heading": "Gallery", "eyebrow": "Ignored"}), ("display", {"layout_variant": "flow"}), ("source", {"collection": "other"}), ("links", [LINK])]:
        bad = deepcopy(media); bad["content"][field] = value
        assert operator_client.post(URL, json=bad).status_code == 422
    media["content"].update(deepcopy(DRAWS["write"]["mediaDefaults"]))
    assert operator_client.post(URL, json=media).status_code == 201


def test_typed_conditional_fields_and_shadowed_home(db, operator_client):
    design(db)
    hero = {"id": "hero", "type": "content_hero", "layout": "content_hero.centered", "content": {"headline": "Words", "body": "Body", "eyebrow": "Label"}}
    assert operator_client.post(URL, json=payload("content", hero)).status_code == 422
    hero["content"]["image"] = PHOTO
    assert operator_client.post(URL, json=payload("content", hero)).status_code == 201
    for layout, values in [("gallery_strip", {"photos": [{"photo": PHOTO}]}), ("call_to_action", {"action": LINK})]:
        assert operator_client.post(URL, json=payload("home", slot(layout, values), slot(layout, values, "second"))).status_code == 422
    assert operator_client.post(URL, json=payload("home", slot("gallery_strip", {"photos": [{"photo": PHOTO}] * 13}))).status_code == 422


@pytest.mark.parametrize("template", ["content", "contact", "home"])
def test_saved_typed_section_round_trip(db, admin_client, template):
    """DES-ORG-4: the owner's PATCH may keep a stored grid, form or hero, not edit it."""
    pages = ROOT / "frontend/tests/admin/pages/admin/legacy-pages.json"
    content = json.loads(pages.read_bytes())[template]
    row = seed_page_row(db, "/" if template == "home" else "/words", template=template, content_json=deepcopy(content))
    url = f"{URL}/{row.id}"
    if template != "home":
        content["sections"][0]["content"]["body"] = "Changed only these words"
    response = admin_client.patch(url, json={"content": content})
    assert response.status_code == 200, response.text
    assert admin_client.get(url).json()["data"]["page"]["content"] == content
    changed = deepcopy(content)
    changed["sections"][-1]["content"]["body"] = "An undrawn edit"
    assert admin_client.patch(url, json={"content": changed}).status_code == 422
    assert admin_client.get(url).json()["data"]["page"]["content"] == content


def test_legacy_mary_occurrences_reorder_remove_edit_and_security(db, operator_client):
    original = (ROOT / "frontend/tests/site/fixtures/mary/cms-live.json").read_bytes()
    home = next(p for p in json.loads(original)["pages"] if p["path"] == "/")
    row = seed_page_row(db, "/", template="home", content_json=deepcopy(home["content"]))
    design(db)
    url = f"{URL}/{row.id}"
    assert operator_client.patch(url, json={"title": "Mary metadata"}).status_code == 200
    response = operator_client.patch(url, json={"content": home["content"]})
    assert response.status_code == 200, response.text
    stable = response.json()["data"]["page"]["content"]
    changed = deepcopy(stable)
    next(s for s in changed["sections"] if s["layout"] == "slot_section.call_to_action")["content"]["values"]["action"] = {**LINK, "label": "New drawn words"}
    assert operator_client.patch(url, json={"content": changed}).status_code == 200
    for modification in ["duplicate", "same-id-duplicate", "modify", "exchange"]:
        candidate = deepcopy(changed)
        legacy = next(s for s in candidate["sections"] if s["layout"] == "slot_section.feature_split")
        if "duplicate" in modification:
            extra = deepcopy(legacy)
            if modification == "duplicate": extra["id"] = "new-id"
            candidate["sections"].append(extra)
        elif modification == "modify": legacy["content"]["values"]["story"] = "New invisible words"
        else: legacy["layout"] = "slot_section.hero"
        assert operator_client.patch(url, json={"content": candidate}).status_code == 422
    changed["sections"].reverse()
    assert operator_client.patch(url, json={"content": changed}).status_code == 200
    changed["sections"] = [s for s in changed["sections"] if s["layout"] != "slot_section.feature_split"]
    assert operator_client.patch(url, json={"content": changed}).status_code == 200
    assert (ROOT / "frontend/tests/site/fixtures/mary/cms-live.json").read_bytes() == original


def test_field_grandfathering_not_budget_and_template_changes(db, operator_client):
    design(db, "classic")
    content = sections_content(slot('call_to_action', {'title': 'Old ignored', 'action': LINK}))
    row = seed_page_row(db, '/', template='home', content_json=content)
    page = operator_client.get(f'{URL}/{row.id}').json()['data']['page']
    design(db)
    url = f"{URL}/{page['id']}"
    assert operator_client.patch(url, json={"content": page["content"]}).status_code == 200
    for replacement in [{"title": "Different"}, {"text": "Old ignored"}]:
        candidate = deepcopy(page["content"])
        candidate["sections"][0]["content"]["values"] = {"action": LINK, **replacement}
        assert operator_client.patch(url, json={"content": candidate}).status_code == 422
    candidate["sections"][0]["content"]["values"] = {"action": LINK}
    assert operator_client.patch(url, json={"content": candidate}).status_code == 200
    # A previous violation from a different page template cannot grant permission.
    assert operator_client.patch(url, json={"template": "content", "path": "/words", "content": sections_content(slot("hero", {"title": "No"}))}).status_code == 422


@pytest.mark.parametrize("value", ["classic", None, "future_design"])
def test_classic_missing_unknown_preserve_normalization(db, operator_client, value):
    design(db, value)
    response = operator_client.post(URL, json=payload('content', slot('text', {'body': 'Body', 'unknown': 'Undrawn field'})))
    assert response.status_code == 422 and 'unknown' in response.text


@pytest.mark.parametrize("href", ["//elsewhere", "//", "/../escape", "/work#ignored", "mailto:owner@example.test"])
def test_home_link_requires_a_drawable_site_path(db, operator_client, href):
    design(db)
    response = operator_client.post(URL, json=payload("home", slot("call_to_action", {"action": {**LINK, "href": href}})))
    assert response.status_code == 422, response.text


def test_legacy_choices_cannot_be_duplicated_or_newly_shadowed(db, operator_client):
    design(db, "classic")
    page = create_page(operator_client, payload("home", slot("call_to_action", {"action": LINK})))
    design(db)
    url = f"{URL}/{page['id']}"
    for new_id in ["section", "another"]:
        candidate = deepcopy(page["content"])
        extra = deepcopy(candidate["sections"][0]); extra["id"] = new_id
        candidate["sections"].append(extra)
        assert operator_client.patch(url, json={"content": candidate}).status_code == 422
    # No explicit new content: the destination template still sees raw stored values.
    # (A words section would now make a words-only Home, DES-HOM-4; a story picture cannot go on Home.)
    story = create_page(operator_client, payload("content", slot("feature_split", {"title": "Story", "story": "Text", "photo": PHOTO})))
    assert operator_client.patch(f"{URL}/{story['id']}", json={"template": "home", "path": "/"}).status_code == 422


@pytest.mark.parametrize("layout,field,values", [
    ("call_to_action", "action", {"action": LINK}),
    ("gallery_strip", "photos", {"photos": [{"photo": PHOTO}]}),
])
@pytest.mark.parametrize("boundary", ["service", "http"])
def test_home_prepend_cannot_reserve_new_choices(db, operator_client, layout, field, values, boundary):
    design(db)
    page = create_page(operator_client, payload("home", slot(layout, values)))
    row = db.get(CmsPage, page["id"])
    assert row is not None
    original = deepcopy(row.content_json)
    title, path = row.title, row.path
    url = f"{URL}/{row.id}"
    # Retry both a fresh identity and a duplicated saved identity. Failed saves
    # must not seed reservations that let the next prepended choice through.
    for new_id in ["new-first", "another-first", "section", "new-first"]:
        candidate = deepcopy(original)
        candidate["sections"].insert(0, slot(layout, deepcopy(values), new_id))
        update = {"title": "Must not mutate", "path": "/changed", "content": candidate}
        if boundary == "service":
            with pytest.raises(CmsPageError, match=rf"Section [12]:.*{field}") as error:
                update_admin_page_db(db, row, CmsPageUpdate(**update))
            assert error.value.status_code == 422
        else:
            response = operator_client.patch(url, json=update)
            assert response.status_code == 422, response.text
            message = response.json()["error"]["message"]
            assert "Section " in message and field in message
        db.refresh(row)
        assert (row.title, row.path, row.content_json) == (title, path, original)
        assert operator_client.get(url).json()["data"]["page"]["content"] == page["content"]


@pytest.mark.parametrize("layout,values", [
    ("call_to_action", {"action": LINK}),
    ("gallery_strip", {"photos": [{"photo": PHOTO}]}),
])
def test_saved_home_choices_reorder_remove_but_not_exchange(db, operator_client, layout, values):
    design(db, "classic")
    row = seed_page_row(db, '/', template='home', content_json=sections_content(slot(layout, values, 'first'), slot(layout, values, 'second')))
    page = operator_client.get(f'{URL}/{row.id}').json()['data']['page']
    design(db)
    url = f"{URL}/{page['id']}"
    candidate = deepcopy(page["content"])
    candidate["sections"].reverse()
    assert operator_client.patch(url, json={"content": candidate}).status_code == 200
    exchanged = deepcopy(candidate)
    exchanged["sections"][0]["id"] = "replacement"
    assert operator_client.patch(url, json={"content": exchanged}).status_code == 422
    candidate["sections"].pop()
    assert operator_client.patch(url, json={"content": candidate}).status_code == 200
    # The remaining effective choice is editable, and can be replaced outright.
    key = "action" if layout == "call_to_action" else "photos"
    candidate["sections"][0]["content"]["values"][key] = (
        {**LINK, "label": "Edited"} if key == "action" else [{"photo": PHOTO, "title": "Edited"}]
    )
    assert operator_client.patch(url, json={"content": candidate}).status_code == 200
    candidate["sections"][0]["id"] = "replacement"
    assert operator_client.patch(url, json={"content": candidate}).status_code == 200


def test_tenant_and_schema_security_are_not_grandfathered(db, sites):
    for owner, value in [(sites.customer, "picture_first"), (sites.landing, "classic")]:
        with use_site(owner.site.id): design(db, value)
    bad = payload("content", slot("hero", {"title": "Opening"}))
    assert sites.customer.client.post(URL, json=bad).status_code == 422
    assert sites.landing.client.post(URL, json=bad).status_code == 422
    with use_site(sites.customer.site.id):
        row = seed_page_row(db, "/unsafe", template="home", content_json=sections_content(slot("feature_split", {"photo": {**PHOTO, "link": {**LINK, "href": "javascript:alert(1)"}}})))
        with pytest.raises(CmsPageError): update_admin_page_db(db, row, CmsPageUpdate(content=row.content_json))
    with use_site(sites.landing.site.id), pytest.raises(CmsPageError, match="not found"):
        update_admin_page_db(db, row, CmsPageUpdate(title="Cross tenant"))
