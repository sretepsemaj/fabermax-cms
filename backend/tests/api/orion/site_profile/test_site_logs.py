from __future__ import annotations

from pathlib import Path

import pytest

from app.core import logging as runtime_logging
from tests.support.helpers.sites import TwoSiteOwners


def test_orion_conversations_are_logged_under_their_own_site(
    sites: TwoSiteOwners, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A folder of its own: other tests log for the same site ids, which every fresh database reuses.
    monkeypatch.setattr(runtime_logging, "RUNTIME_LOG_ROOT", tmp_path)
    res = sites.customer.client.post("/api/orion/v1/site-profile/decide", json={"message": "We are a bakery"})

    assert res.status_code == 200, res.text
    sites_root = runtime_logging.RUNTIME_LOG_ROOT / "orion" / "sites"
    assert list((sites_root / str(sites.customer.site.id)).rglob("*.jsonl"))
    assert not (sites_root / str(sites.landing.site.id)).exists()
