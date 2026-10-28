from __future__ import annotations

import shutil
import uuid
from collections.abc import Iterator
from pathlib import Path

import pytest

from app.services.export.builder import SERVER_ONLY_MARKER, prepare_static_export_src


@pytest.fixture
def export_src(tmp_path: Path) -> Iterator[Path]:
    """The frontend source as a static export build sees it."""
    src = prepare_static_export_src(tmp_path / f"export-test-{uuid.uuid4().hex[:8]}")
    yield src / "pages"
    shutil.rmtree(src, ignore_errors=True)


def test_server_only_pages_are_left_out_of_a_static_export(export_src: Path) -> None:
    assert not (export_src / "login.astro").exists()
    assert not (export_src / "signup.astro").exists()


def test_no_page_in_a_static_export_needs_the_server(export_src: Path) -> None:
    server_only = [path.name for path in export_src.rglob("*.astro") if SERVER_ONLY_MARKER in path.read_text()]

    assert server_only == []


def test_site_pages_stay_and_are_prerendered(export_src: Path) -> None:
    for page in ("[...path].astro", "[collection]/[category]/index.astro", "[collection]/[category]/[slug].astro"):
        assert "export const prerender = true;" in (export_src / page).read_text()
