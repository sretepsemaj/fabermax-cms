"""DES-CON-1: temporary-database save/update/read and frozen Classic rendering."""
import json
import os
import shutil
import subprocess
from dataclasses import replace
from pathlib import Path

import pytest

from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS
from app.schemas.page_content.slot_section import SlotSection
from tests.support.payloads.cms_pages import (
    action,
    create_page,
    page_payload,
    sections_content,
)

KEY = "slot_section.contact_visit"
ROOT = Path(__file__).resolve().parents[4]


def section(values, variant="beside_photo"):
    return {"id": "saved_contact", "type": "slot_section", "layout": KEY,
            "settings": {"variant": variant}, "content": {"values": values}}


def payload(path, values, template="content"):
    data = page_payload(path, template=template)
    data["content"] = sections_content(section(values))
    return data


def test_optional_slot_kinds_and_admin_metadata_round_trip(admin_client):
    response = admin_client.get("/api/admin/v1/slot-layouts")
    assert response.status_code == 200
    layout = next(x for x in response.json()["data"]["items"] if x["key"] == KEY)
    slots = {s["name"]: s for s in layout["slots"]}
    assert slots["name"]["kind"] == "text"
    assert slots["socials"]["kind"] == "list"
    assert [(s["name"], s["kind"]) for s in slots["socials"]["fields"]] == [("link", "link")]
    for field in ["name", "socials", "socials.link"]:
        for metadata in ["labels", "hints", "examples"]:
            assert layout[metadata][field]
    for template in ["content", "contact"]:
        page = create_page(admin_client, payload("/optional-" + template, dict.fromkeys(slots, ""), template))
        url = f'/api/admin/v1/pages/{page["id"]}'
        assert page["content"]["sections"][0]["content"]["values"] == {}
        values = {"name": "Mary <&> Silverwood", "socials": [
            {"link": action(f"Social {i}", f"https://example.test/{i}")} for i in range(3)]}
        res = admin_client.patch(url, json={"content": sections_content(section(values))})
        assert res.status_code == 200, res.text
        res = admin_client.get(url)
        assert res.status_code == 200
        saved = res.json()["data"]["page"]["content"]["sections"][0]["content"]["values"]
        assert saved == values
        res = admin_client.patch(url, json={"content": sections_content(section({}))})
        assert res.status_code == 200
        assert admin_client.get(url).json()["data"]["page"]["content"]["sections"][0]["content"]["values"] == {}


@pytest.mark.parametrize("values", [
    {"unknown": ""}, {"unknown": "populated"}, {"name": 42}, {"title": False}, {"intro": []},
    {"address": {}}, {"hours": 42}, {"reach_label": []}, {"address_label": 42}, {"hours_label": False},
    {"photo": {}}, {"photo": False}, {"socials": False}, {"socials": "not a list"},
    {"socials": [{"unknown": ""}]}, {"socials": [{"link": False}]},
    {"socials": [{"link": action("Unsafe", "javascript:alert(1)")}]},
    {"action": action("Unsafe", "javascript:alert(1)")},
    {"email": action("Email", "https://example.test")}, {"email": action("Email", "mailto:not-email")},
    {"email": action("Email", 'mailto:"bad"@example.test')},
    {"phone": action("Phone", "tel:+1++2")},
    {"phone": action("Phone", "mailto:artist@example.test")}, {"phone": action("Phone", "tel:no-number")},
])
def test_invalid_contact_rejected_on_create_and_update(admin_client, values):
    page = create_page(admin_client, payload("/valid-contact", {}))
    url = f'/api/admin/v1/pages/{page["id"]}'
    assert admin_client.post("/api/admin/v1/pages", json=payload("/invalid-contact", values)).status_code in (400, 422)
    assert admin_client.patch(url, json={"content": sections_content(section(values))}).status_code in (400, 422)
    assert admin_client.get(url).json()["data"]["page"]["content"]["sections"][0]["content"]["values"] == {}


def test_saved_legacy_classic_html_and_scoped_styles_unchanged(admin_client, monkeypatch, tmp_path):
    """A real Astro build compares frozen d60c529 against newly saved sections, all variants."""
    frozen = json.loads((ROOT / "backend/tests/support/fixtures/contact_visit_d60c529.json").read_text())
    current = BUILTIN_LAYOUTS[KEY]
    old = replace(current, source=frozen["source"], css=frozen["css"])
    values = {"title": "Legacy studio", "intro": "Visits <&> by appointment.",
              "photo": {"source": "path", "path": "/media/legacy.webp", "alt": "Legacy photograph"},
              "reach_label": "Reach us", "email": action("Legacy email", "mailto:legacy@example.test"),
              "phone": action("Legacy phone", "tel:+15551234567"),
              "address_label": "Studio", "address": "12 Main Street\nSpringfield",
              "hours_label": "Hours", "hours": "By appointment", "action": action("Directions", "https://example.test")}
    frontend = tmp_path / "frontend"
    shutil.copytree(ROOT / "frontend", frontend, ignore=shutil.ignore_patterns("node_modules", "dist", ".astro"))
    source = frontend / ".classic-test-src/pages"
    source.mkdir(parents=True)
    for variant in ("beside_photo", "in_a_row", "panel"):
        monkeypatch.setitem(BUILTIN_LAYOUTS, KEY, old)
        before = SlotSection.model_validate(section(values, variant)).model_dump()
        monkeypatch.setitem(BUILTIN_LAYOUTS, KEY, current)
        data = page_payload("/legacy-" + variant)
        data["content"] = sections_content(before)
        page = create_page(admin_client, data)
        after = admin_client.get(f'/api/admin/v1/pages/{page["id"]}').json()["data"]["page"]["content"]["sections"][0]
        assert after["settings"]["variant"] == variant
        for when, saved in [("before", before), ("after", after)]:
            (source / f"{variant}-{when}.astro").write_text(
                "---\nimport SlotSection from '../../src/features/pages/sections/public/slot/SlotSection.astro';\n"
                + f"const section = {json.dumps(saved)};\n---\n<SlotSection section={{section}} />\n")
    (frontend / ".classic-test.config.mjs").write_text(
        "export default {output:'static',srcDir:'.classic-test-src',publicDir:'.empty-public',"
        "outDir:'.classic-test-dist',vite:{cacheDir:'.classic-test-cache'}};\n")
    home = tmp_path / "home"
    home.mkdir()
    env = {**os.environ, "ASTRO_TELEMETRY_DISABLED": "1", "HOME": str(home)}
    result = subprocess.run(["node", "/node_modules/astro/astro.js", "build", "--config", ".classic-test.config.mjs"],
                            cwd=frontend, env=env, capture_output=True, text=True, timeout=120, check=False)
    assert result.returncode == 0, result.stdout + result.stderr
    for variant in ("beside_photo", "in_a_row", "panel"):
        before = (frontend / f".classic-test-dist/{variant}-before/index.html").read_bytes()
        after = (frontend / f".classic-test-dist/{variant}-after/index.html").read_bytes()
        assert b"Legacy studio" in before and b"mailto:legacy@example.test" in before
        assert b"data-slot-section" in before and b"<style" in before
        assert after == before
