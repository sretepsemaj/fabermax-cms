from __future__ import annotations

from pathlib import Path

import pytest

from app.services.site_import.fetch import HttpFetcher, ImportFetchError


@pytest.mark.parametrize("url", ["file:///etc/passwd", "ftp://example.com/x", "example.com"])
def test_only_web_addresses_are_read(tmp_path: Path, url: str) -> None:
    with pytest.raises(ImportFetchError):
        HttpFetcher(tmp_path).get_text(url)
