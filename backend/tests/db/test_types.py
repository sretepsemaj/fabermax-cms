from __future__ import annotations

from datetime import UTC, datetime, timedelta, timezone

from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.models import CmsPage
from tests.support.payloads.cms_pages import seed_page_row

BERLIN_SUMMER = timezone(timedelta(hours=2))


def _reload(db: Session, page_id: int) -> CmsPage:
    db.expire_all()
    page = db.get(CmsPage, page_id)
    assert page is not None
    return page


def test_timestamps_read_back_as_utc(db: Session) -> None:
    page = seed_page_row(db, "/about")

    created_at = _reload(db, page.id).created_at

    assert created_at.tzinfo is UTC


def test_timestamp_in_another_zone_is_stored_as_utc(db: Session) -> None:
    page = seed_page_row(db, "/about")
    page.created_at = datetime(2026, 7, 1, 14, 0, tzinfo=BERLIN_SUMMER)
    db.commit()

    created_at = _reload(db, page.id).created_at

    assert created_at == datetime(2026, 7, 1, 12, 0, tzinfo=UTC)


def test_naive_timestamp_from_older_rows_reads_as_utc(db: Session) -> None:
    page = seed_page_row(db, "/about")
    db.execute(
        text("update cms_pages set created_at = '2026-01-02 03:04:05.000000' where id = :id"),
        {"id": page.id},
    )
    db.commit()

    created_at = _reload(db, page.id).created_at

    assert created_at == datetime(2026, 1, 2, 3, 4, 5, tzinfo=UTC)


def test_api_sends_timestamps_with_timezone(admin_client: TestClient, db: Session) -> None:
    page = seed_page_row(db, "/about")

    res = admin_client.get(f"/api/admin/v1/pages/{page.id}")

    created_at = res.json()["data"]["page"]["created_at"]
    assert created_at.endswith(("Z", "+00:00")), created_at
