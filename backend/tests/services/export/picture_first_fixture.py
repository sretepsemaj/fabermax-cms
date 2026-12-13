"""Immutable Mary input and disposable local images for visitor export tests."""
import json
from copy import deepcopy
from pathlib import Path
from urllib.parse import urlsplit

from app.schemas.export import (
    ExportBuildSettings,
    ExportPreflightResult,
    ExportPreflightSummary,
)
from app.services.export.media import iter_media_urls
from app.services.export.snapshot import write_export_snapshot_files

ROOT = Path(__file__).resolve().parents[4]


def snapshot(*, broken=False, design="picture_first"):
    fixture = json.loads((ROOT / "frontend/tests/designs/fixtures/mary/cms-live.json").read_text())
    data = deepcopy(fixture)
    data["site"]["identity"]["page_design"] = design
    if broken:
        contact = next(page for page in data["pages"] if page["path"] == "/contact")
        contact["content"]["sections"] = [{"id": "broken-contact", "type": "slot_section", "layout": "slot_section.hero", "content": {"values": {"title": "Unsupported"}}}]
        about = next(page for page in data["pages"] if page["path"] == "/about")
        scene = next(section for section in about["content"]["sections"] if section["layout"] == "slot_section.picture_scenes")
        parts = scene["content"]["values"]["sections"]
        scene["content"]["values"]["sections"] = [deepcopy(parts[i % len(parts)]) for i in range(5)]
    return {"site_config": data["site"], "site_profile": {}, "header_nav": {}, "footer": {"show_site_name": True},
            "pages": [page for page in data["pages"] if page["published"]], "media": data["media"], "redirects": []}


def seed_media(data, media):
    fixtures = ROOT / "frontend/tests/designs/fixtures/mary"
    fallback = next(fixtures.glob("*.webp"))
    for url in iter_media_urls(data):
        path = urlsplit(url).path
        target = media / path.removeprefix("/media/")
        target.parent.mkdir(parents=True, exist_ok=True)
        source = fixtures / Path(path).name
        target.write_bytes((source if source.is_file() else fallback).read_bytes())


def write_snapshot(data, directory, *, site_url="https://static.example"):
    write_export_snapshot_files(snapshot=data, snapshot_dir=directory, run_id="controlled-fixture",
                                settings=ExportBuildSettings(public_site_url=site_url, base_path="/folio"),
                                preflight=ExportPreflightResult(ready=True, summary=ExportPreflightSummary()))
