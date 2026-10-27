from __future__ import annotations

import logging

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

from tests.support.api import assert_api_success
from tests.support.payloads.media import upload_media_item


def _set(db: Session, sql: str, **params: object) -> None:
    db.execute(text(sql), params)
    db.commit()


def test_admin_media_list_survives_unknown_stored_choices(
    admin_client: TestClient, db: Session, caplog: pytest.LogCaptureFixture
) -> None:
    item = upload_media_item(admin_client)
    # A legacy role, status and preset that today's request schemas would reject.
    _set(
        db,
        "update media set media_role = 'gallery_image', status = 'live', "
        "detail_display_preset = 'panorama' where file_key = :key",
        key=item["file_key"],
    )

    with caplog.at_level(logging.WARNING):
        res = admin_client.get("/api/admin/v1/media")

    media = assert_api_success(res, resource="admin.media", action="list")["data"]["items"][0]
    assert (media["media_role"], media["status"], media["detail_display_preset"]) == (
        "media_image",
        "draft",
        "square",
    )
    assert "gallery_image" in caplog.text


def test_unknown_stored_media_status_is_never_public(
    admin_client: TestClient, db: Session
) -> None:
    item = upload_media_item(admin_client, status="published")
    _set(db, "update media set status = 'live' where file_key = :key", key=item["file_key"])

    res = admin_client.get("/api/public/v1/media")

    items = assert_api_success(res, resource="public.media", action="list")["data"]["items"]
    assert [m["file_key"] for m in items] == []


def test_header_survives_unknown_stored_layout(admin_client: TestClient, db: Session) -> None:
    admin_client.get("/api/admin/v1/header-nav")  # creates the row
    _set(db, "update header_nav_settings set layout_preset = 'retired-layout', nav_font_size = 'huge'")

    res = admin_client.get("/api/public/v1/header-nav")

    header = assert_api_success(res, resource="public.header_nav", action="get")["data"]
    assert (header["layout_preset"], header["nav_font_size"]) == ("logo-site-inline-split", "md")


def test_footer_survives_unknown_stored_layout(admin_client: TestClient, db: Session) -> None:
    admin_client.get("/api/admin/v1/footer")
    _set(db, "update footer_settings set layout_preset = 'retired-layout'")

    res = admin_client.get("/api/public/v1/footer")

    footer = assert_api_success(res, resource="public.footer", action="get")["data"]
    assert footer["layout_preset"] == "brand-links-copyright"


def test_site_profile_survives_unknown_stored_status(admin_client: TestClient, db: Session) -> None:
    admin_client.get("/api/admin/v1/site-profile")
    _set(db, "update site_profiles set status = 'banana'")

    res = admin_client.get("/api/admin/v1/site-profile")

    profile = assert_api_success(res, resource="admin.site_profile", action="get")["data"]
    assert profile["status"] == "active"
