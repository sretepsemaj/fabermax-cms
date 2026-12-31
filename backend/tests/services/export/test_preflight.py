from __future__ import annotations

from pathlib import Path

from app.services.export.preflight import analyze_export_state


def test_preflight_reports_ready_counts_when_published_state_is_exportable(tmp_path: Path) -> None:
    media_root = tmp_path / "media"
    image = media_root / "images" / "library" / "webp" / "work.webp"
    thumb = media_root / "images" / "library" / "thumbs" / "work-thumb.webp"
    image.parent.mkdir(parents=True)
    thumb.parent.mkdir(parents=True)
    image.write_bytes(b"image")
    thumb.write_bytes(b"thumb")

    result = analyze_export_state(
        pages=[
            {
                "id": 1,
                "title": "Home",
                "path": "/",
                "template": "home",
                "published": True,
                "content": {"schema": "page.sections.v1", "sections": []},
            }
        ],
        media=[
            {
                "id": "1",
                "file_key": "work",
                "status": "published",
                "file_path": "/media/images/library/webp/work.webp",
                "thumb_path": "/media/images/library/thumbs/work-thumb.webp",
                "file_size": 5,
            }
        ],
        media_root=media_root,
    )

    assert result.ready is True
    assert result.summary.published_page_count == 1
    assert result.summary.published_media_count == 1
    assert result.summary.missing_media_count == 0
    assert result.summary.unsupported_template_count == 0
    assert result.summary.route_issue_count == 0
    assert result.errors == []


def test_preflight_reports_missing_media_unsupported_template_and_route(tmp_path: Path) -> None:
    result = analyze_export_state(
        pages=[
            {
                "id": 1,
                "title": "Legacy",
                "path": "/admin/export",
                "template": "legacy",
                "published": True,
                "content": {"hero": "/media/images/home/webp/missing.webp"},
            },
            {
                "id": 2,
                "title": "Contact",
                "path": "/contact",
                "template": "contact",
                "published": True,
                "content": {
                    "schema": "page.sections.v1",
                    "sections": [{"type": "contact_form_block", "content": {}}],
                },
            },
        ],
        media=[
            {
                "id": "2",
                "file_key": "missing",
                "status": "published",
                "file_path": "/media/images/library/webp/missing.webp",
                "thumb_path": None,
                "file_size": 10,
            }
        ],
        media_root=tmp_path / "media",
    )

    assert result.ready is False
    assert result.summary.published_page_count == 2
    assert result.summary.published_media_count == 1
    assert result.summary.missing_media_count == 2
    assert result.summary.unsupported_template_count == 1
    assert result.summary.route_issue_count == 1
    assert {item.code for item in result.errors} >= {
        "EXPORT_UNSUPPORTED_TEMPLATE",
        "EXPORT_RESERVED_ROUTE",
        "EXPORT_MEDIA_FILE_MISSING",
    }
    # DES-ONE-5: the older contact form block is never saved, so it raises no form warning.
    assert not any(item.code == "EXPORT_CONTACT_FORM_STATIC_LIMITATION" for item in result.warnings)


if __name__ == "__main__":
    import tempfile

    test_preflight_reports_ready_counts_when_published_state_is_exportable(Path(tempfile.mkdtemp()))
    test_preflight_reports_missing_media_unsupported_template_and_route(Path(tempfile.mkdtemp()))
    print("export preflight tests passed")
