"""IMP-SAV-1: read-only saved acquisition with no page network fallback."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from app.services.site_import import saved
from app.services.site_import.apply.writer import _download_url
from app.services.site_import.fetch import DOCUMENT_MAX_BYTES, ImportFetchError
from app.services.site_import.saved import SavedFetcher, saved_source_url
from app.services.site_import.squarespace.reader import read_squarespace_site
from tests.support.helpers.site_import import BASE, PDF_BYTES, png_bytes
from tests.support.helpers.site_import_saved import (
    deny_network,
    raw_path,
    saved_run,
    snapshot,
    write_raw,
)


@pytest.fixture(autouse=True)
def offline(monkeypatch):
    deny_network(monkeypatch)


def test_saved_plan_equals_fixture_and_does_not_write(tmp_path):
    plan, _, _ = saved_run(tmp_path)
    before = snapshot(tmp_path)
    assert read_squarespace_site(BASE, SavedFetcher(tmp_path), picture_first=True).model_dump() == plan.model_dump()
    assert snapshot(tmp_path) == before


def test_raw_body_preserves_whitespace_and_mixed_line_endings(tmp_path):
    url = BASE + "/exact"
    body = " \r\nfirst\nsecond\rlast  \n\n"
    write_raw(tmp_path, url, body)
    assert SavedFetcher(tmp_path).get_text(url) == body


@pytest.mark.parametrize("contents", [None, b"https://wrong.example/\nbody", b"\xff\nbody"])
def test_missing_mismatched_and_invalid_raw_are_actionable(tmp_path, contents):
    url = BASE + "/exact"
    path = write_raw(tmp_path, url, "body")
    path.unlink()
    if contents is not None:
        path.write_bytes(contents)
    with pytest.raises(ImportFetchError, match=url):
        SavedFetcher(tmp_path).get_text(url)


def test_missing_optional_page_is_noted_but_essential_pages_fail(tmp_path):
    saved_run(tmp_path)
    raw_path(tmp_path, BASE + "/about?format=json").unlink()
    plan = read_squarespace_site(BASE, SavedFetcher(tmp_path))
    assert not any(p.path == "/about" for p in plan.pages)
    assert any("Could not read /about" in n and "saved copy" in n for n in plan.notes)
    home = raw_path(tmp_path, BASE + "/?format=json")
    original = home.read_bytes()
    home.unlink()
    with pytest.raises(ImportFetchError):
        read_squarespace_site(BASE, SavedFetcher(tmp_path))
    home.write_bytes(original)
    raw_path(tmp_path, BASE + "/sitemap.xml").unlink()
    with pytest.raises(ImportFetchError):
        read_squarespace_site(BASE, SavedFetcher(tmp_path))


@pytest.mark.parametrize("plan", ["original", "missing", "no-source", "invalid-source", "malformed"])
def test_source_discovery(tmp_path, plan):
    saved_run(tmp_path)
    if plan == "missing":
        (tmp_path / "plan.json").unlink()
    elif plan == "no-source":
        (tmp_path / "plan.json").write_text("{}")
    elif plan == "invalid-source":
        (tmp_path / "plan.json").write_text('{"source_url": "file:///bad"}')
    elif plan == "malformed":
        (tmp_path / "plan.json").write_text("{")
    assert saved_source_url(tmp_path) == BASE


def test_plan_source_takes_precedence_and_missing_source_is_clear(tmp_path):
    saved_run(tmp_path)
    (tmp_path / "plan.json").write_text('{"source_url": "https://different.example/page"}')
    assert saved_source_url(tmp_path) == "https://different.example"
    (tmp_path / "plan.json").unlink()
    raw_path(tmp_path, BASE + "/sitemap.xml").unlink()
    with pytest.raises(ImportFetchError, match="No usable source"):
        saved_source_url(tmp_path)


def test_local_assets_types_query_matching_and_cached_limits(tmp_path):
    _, spec, _ = saved_run(tmp_path)
    before = snapshot(tmp_path)
    fetcher = SavedFetcher(tmp_path)
    for media in spec.media:
        assert fetcher.get_file(_download_url(media.image_url)) == (png_bytes(), "image/png")
    for doc in spec.documents:
        assert fetcher.get_file(doc.url + "?download=1", max_bytes=DOCUMENT_MAX_BYTES) == (PDF_BYTES, "application/pdf")
    assert snapshot(tmp_path) == before
    for group in ("pictures", "documents"):
        for path in (tmp_path / group).iterdir():
            path.unlink()
    for url, body in [(m.image_url, png_bytes()) for m in spec.media] + [(d.url, PDF_BYTES) for d in spec.documents]:
        assert fetcher.get_file(url + "?another=query", max_bytes=len(body))[0] == body
        with pytest.raises(ImportFetchError, match="larger"):
            fetcher.get_file(url, max_bytes=len(body) - 1)


@pytest.mark.parametrize("folders", [False, True])
def test_only_unlisted_files_fall_back_and_download_once(tmp_path, monkeypatch, folders):
    if folders:
        (tmp_path / "pictures").mkdir()
        (tmp_path / "documents").mkdir()
    calls = []

    class FakeHttp:
        def __init__(self, raw_dir):
            pass

        def get_file(self, url, *, max_bytes):
            calls.append((url, max_bytes))
            return b"bytes", "image/png"

    monkeypatch.setattr(saved, "HttpFetcher", FakeHttp)
    fetcher = SavedFetcher(tmp_path)
    url = "https://images.squarespace-cdn.com/new.png?format=1500w"
    before = snapshot(tmp_path)
    assert fetcher.get_file(url, max_bytes=7) == (b"bytes", "image/png")
    assert fetcher.get_file(url.split("?")[0], max_bytes=5)[0] == b"bytes"
    with pytest.raises(ImportFetchError):
        fetcher.get_file(url, max_bytes=4)
    assert calls == [(url, 7)]
    assert snapshot(tmp_path) == before


@pytest.mark.parametrize("name", ["../outside.png", "/tmp/outside.png", "nested/../../outside.png", "missing.png"])
def test_indexed_unsafe_or_missing_files_never_download(tmp_path, name):
    saved_run(tmp_path)
    (tmp_path / "pictures/manifest.json").write_text(json.dumps({"downloaded": [{"source": BASE, "file": name}]}))
    with pytest.raises(ImportFetchError, match=BASE):
        SavedFetcher(tmp_path).get_file(BASE)


def test_symlink_escape_and_uncached_oversize_are_errors(tmp_path):
    _, spec, _ = saved_run(tmp_path)
    image = tmp_path / "pictures/file-0.png"
    image.unlink()
    image.symlink_to(tmp_path / "documents/file-0.pdf")
    with pytest.raises(ImportFetchError, match="escapes"):
        SavedFetcher(tmp_path).get_file(spec.media[0].image_url)
    with pytest.raises(ImportFetchError, match="larger"):
        SavedFetcher(tmp_path).get_file(spec.documents[0].url, max_bytes=2)


@pytest.mark.parametrize("manifest", ["{", "[]", "{}", '{"downloaded": {}}', '{"downloaded": [{}]}'])
def test_malformed_manifest_does_not_authorize_fallback(tmp_path, manifest):
    (tmp_path / "pictures").mkdir()
    (tmp_path / "pictures/manifest.json").write_text(manifest)
    with pytest.raises(ImportFetchError, match="Malformed saved manifest"):
        SavedFetcher(tmp_path).get_file(BASE + "/unlisted.png")


def test_invalid_manifest_source_does_not_authorize_fallback(tmp_path):
    (tmp_path / "pictures").mkdir()
    (tmp_path / "pictures/manifest.json").write_text(json.dumps({
        "downloaded": [{"source": "not-a-url", "file": "file.png"}],
    }))
    with pytest.raises(ImportFetchError, match="Malformed source"):
        SavedFetcher(tmp_path).get_file(BASE + "/unlisted.png")


def test_unreadable_local_files_and_manifest_raise_import_errors(tmp_path, monkeypatch):
    _, spec, _ = saved_run(tmp_path)
    original = Path.open

    def refuse(path, *args, **kwargs):
        if path.suffix == ".png":
            raise PermissionError("test denied")
        return original(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", refuse)
    with pytest.raises(ImportFetchError, match="test denied"):
        SavedFetcher(tmp_path).get_file(spec.media[0].image_url)
    (tmp_path / "pictures/manifest.json").unlink()
    (tmp_path / "pictures/manifest.json").mkdir()
    with pytest.raises(ImportFetchError, match="manifest"):
        SavedFetcher(tmp_path).get_file(BASE + "/unlisted.png")


def test_programming_errors_are_not_hidden(tmp_path, monkeypatch):
    class Bug:
        def __init__(self, raw_dir):
            pass

        def get_file(self, *args, **kwargs):
            raise TypeError("bug")

    monkeypatch.setattr(saved, "HttpFetcher", Bug)
    with pytest.raises(TypeError, match="bug"):
        SavedFetcher(tmp_path).get_file(BASE)
