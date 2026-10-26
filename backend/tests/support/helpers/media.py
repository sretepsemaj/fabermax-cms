from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient
from httpx import Response

from app.core import config
from tests.support.api import assert_status

URL = "/api/admin/v1/media"
RESOURCE = "admin.media"
UNKNOWN_KEY = "no-such-media"


def media_file(url: str | None) -> Path:
    assert url is not None
    return config.MEDIA_DIR / url.removeprefix("/media/")


def assert_media_error(res: Response, *, action: str, code: str, status_code: int) -> None:
    """Envelope error check that tolerates the current `ADMIN_Media_*` casing.

    The exact code is pinned by test_media_error_codes_are_upper_snake_case.
    """
    body = assert_status(res, status_code)
    assert body["ok"] is False
    assert body["data"] is None
    assert body["meta"] == {"resource": RESOURCE, "action": action, "count": None}
    assert body["error"]["code"].upper() == code
    assert body["error"]["message"]


def save_media(client: TestClient, file_key: str, **form: str) -> Response:
    return client.post(f"{URL}/{file_key}/save", data=form)
