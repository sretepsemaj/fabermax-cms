from __future__ import annotations

import urllib.error
import urllib.request
from pathlib import Path
from typing import Self
from unittest.mock import patch

import pytest

from app.services.site_import.fetch import HttpFetcher, ImportFetchError


@pytest.mark.parametrize("url", ["file:///etc/passwd", "ftp://example.com/x", "example.com"])
def test_only_web_addresses_are_read(tmp_path: Path, url: str) -> None:
    with pytest.raises(ImportFetchError):
        HttpFetcher(tmp_path).get_text(url)


class _Answer:
    headers = type("H", (), {"get_content_type": staticmethod(lambda: "image/png")})()

    def __enter__(self) -> Self:
        return self

    def __exit__(self, *args: object) -> None:
        return None

    def read(self, _size: int) -> bytes:
        return b"png"


def _http_error(code: int) -> urllib.error.HTTPError:
    return urllib.error.HTTPError("https://images.example/a.png", code, "error", {}, None)  # type: ignore[arg-type]


def test_a_supplied_guarded_opener_is_used_for_requests(tmp_path: Path) -> None:
    opener = urllib.request.build_opener()
    fetcher = HttpFetcher(tmp_path, pause=0, opener=opener)
    with patch.object(opener, "open", return_value=_Answer()) as opened, patch("urllib.request.urlopen") as default:
        assert fetcher.get_file("https://images.example/a.png") == (b"png", "image/png")
    assert opened.call_count == 1
    default.assert_not_called()


def test_a_server_error_is_tried_again(tmp_path: Path) -> None:
    fetcher = HttpFetcher(tmp_path, pause=0, retry_waits=(0, 0))
    with patch("urllib.request.urlopen", side_effect=[_http_error(500), _http_error(503), _Answer()]) as urlopen:
        assert fetcher.get_file("https://images.example/a.png") == (b"png", "image/png")
    assert urlopen.call_count == 3


def test_a_missing_file_is_not_tried_again(tmp_path: Path) -> None:
    fetcher = HttpFetcher(tmp_path, pause=0, retry_waits=(0, 0))
    with patch("urllib.request.urlopen", side_effect=[_http_error(404)]) as urlopen, pytest.raises(ImportFetchError):
        fetcher.get_file("https://images.example/a.png")
    assert urlopen.call_count == 1


def test_it_gives_up_after_the_last_try(tmp_path: Path) -> None:
    fetcher = HttpFetcher(tmp_path, pause=0, retry_waits=(0, 0))
    with patch("urllib.request.urlopen", side_effect=[_http_error(500)] * 3), pytest.raises(ImportFetchError, match="500"):
        fetcher.get_file("https://images.example/a.png")
