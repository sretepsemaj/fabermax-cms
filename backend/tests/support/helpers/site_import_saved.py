"""Synthetic saved runs of the made-up Squarespace site; never real import data."""
from __future__ import annotations

import hashlib
import json
import socket
import urllib.request
from pathlib import Path

import pytest

from app.cms.starters import STARTERS
from app.services.site_import.apply.onto_starter import build_starter_spec
from app.services.site_import.squarespace.reader import read_squarespace_site
from tests.support.helpers.site_import import (
    _PAGES,
    BASE,
    PDF_BYTES,
    FixtureFetcher,
    png_bytes,
)

FLAGS = ["--starter", "gallery_jeweler", "--collection", "jewelry", "--contact-email", "hello@studio.example"]
DOCUMENT_URL = BASE + "/s/press.pdf"


def raw_path(folder: Path, url: str) -> Path:
    return folder / "raw" / (hashlib.sha256(url.encode()).hexdigest()[:16] + ".txt")


def write_raw(folder: Path, url: str, body: str) -> Path:
    path = raw_path(folder, url)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((url + "\n" + body).encode())
    return path


def snapshot(folder: Path) -> dict:
    return {str(p.relative_to(folder)): (p.read_bytes(), p.stat().st_mtime_ns)
            for p in folder.rglob("*") if p.is_file()}


def saved_run(folder: Path):
    fixture = FixtureFetcher()
    overrides = {path: fixture.get_text(BASE + path).replace("https://images.example/", "https://images.squarespace-cdn.com/")
                 for path in _PAGES}
    about = json.loads(overrides["/about?format=json"])
    about["mainContent"] += f'<h2><a href="{DOCUMENT_URL}">Press article</a></h2>'
    overrides["/about?format=json"] = json.dumps(about)
    for path, body in overrides.items():
        write_raw(folder, BASE + path, body)
    plan = read_squarespace_site(BASE, FixtureFetcher(overrides=overrides))
    (folder / "plan.json").write_text(plan.model_dump_json(indent=2))
    spec = build_starter_spec(plan, STARTERS["gallery_jeweler"], site_name="Studio", collection="jewelry",
                              collection_label="Jewelry", contact_email="hello@studio.example")
    assert spec.media and spec.documents
    for group, key, urls, extension, body in (
        ("pictures", "downloaded", dict.fromkeys(m.image_url for m in spec.media), "png", png_bytes()),
        ("documents", "documents", dict.fromkeys(d.url for d in spec.documents), "pdf", PDF_BYTES),
    ):
        directory = folder / group
        directory.mkdir()
        entries = []
        for index, url in enumerate(urls):
            name = f"file-{index}.{extension}"
            (directory / name).write_bytes(body)
            entries.append({"source": url, "file": name})
        (directory / "manifest.json").write_text(json.dumps({key: entries}))
    return plan, spec, overrides


def deny_network(monkeypatch: pytest.MonkeyPatch) -> None:
    def denied(*args, **kwargs):
        raise AssertionError("Real network is forbidden in saved import tests")

    monkeypatch.setattr(urllib.request, "urlopen", denied)
    monkeypatch.setattr(urllib.request.OpenerDirector, "open", denied)
    monkeypatch.setattr(socket, "create_connection", denied)
    monkeypatch.setattr(socket.socket, "connect", denied)
