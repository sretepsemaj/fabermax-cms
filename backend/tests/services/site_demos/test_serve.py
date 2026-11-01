from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen

import pytest

from app.services.site_demos.serve import local_server


def test_local_server_sets_non_indexing_headers(tmp_path: Path) -> None:
    (tmp_path / "index.html").write_text("Fictional demonstration")
    with local_server(tmp_path) as origin, urlopen(origin, timeout=5) as response:
        assert origin.startswith("http://127.0.0.1:")
        assert "noindex" in response.headers["X-Robots-Tag"]
        assert response.headers["Cache-Control"] == "no-store"
        assert "form-action 'none'" in response.headers["Content-Security-Policy"]
        assert "connect-src 'none'" in response.headers["Content-Security-Policy"]


def test_local_server_does_not_list_directories(tmp_path: Path) -> None:
    (tmp_path / "private.txt").write_text("Not a directory listing")
    with local_server(tmp_path) as origin, pytest.raises(HTTPError) as error:
        urlopen(origin, timeout=5)
    assert error.value.code == 404
