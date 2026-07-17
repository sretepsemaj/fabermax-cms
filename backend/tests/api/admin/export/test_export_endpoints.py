from __future__ import annotations

import os
import tempfile
from pathlib import Path


def main() -> None:
    data_dir = Path(tempfile.mkdtemp(prefix="cms-export-endpoints-"))
    os.environ["DATA_DIR"] = str(data_dir)
    os.environ["DB_PATH"] = str(data_dir / "app.db")
    os.environ["DATABASE_URL"] = f"sqlite:///{data_dir / 'app.db'}"

    from app.api.endpoints.admin.export import (
        get_export_runs,
        get_export_status,
        post_export_build,
        post_export_preflight,
    )
    from app.db import SessionLocal, init_db
    from app.models import CmsPage, Media

    init_db()
    media_file = data_dir / "media" / "images" / "library" / "webp" / "endpoint.webp"
    media_file.parent.mkdir(parents=True)
    media_file.write_bytes(b"endpoint")

    with SessionLocal() as db:
        db.add(
            CmsPage(
                title="Home",
                path="/",
                template="home",
                published=True,
                show_in_nav=True,
                content_json={"schema": "page.sections.v1", "sections": []},
            )
        )
        db.add(
            Media(
                file_key="endpoint",
                media_type="image",
                media_role="media_image",
                status="published",
                file_path="/media/images/library/webp/endpoint.webp",
                slug="endpoint",
                title="Endpoint",
            )
        )
        db.commit()

        status_response = get_export_status(None, db)
        assert status_response.ok is True
        assert status_response.meta.resource == "admin.export"
        assert status_response.meta.action == "status"
        assert status_response.data is not None
        assert status_response.data.preflight.ready is True

        preflight_response = post_export_preflight(None, db)
        assert preflight_response.ok is True
        assert preflight_response.meta.action == "preflight"
        assert preflight_response.data is not None
        assert preflight_response.data.summary.published_page_count == 1

        build_response = post_export_build(None, None, db)
        assert build_response.ok is True
        assert build_response.meta.action == "build"
        assert build_response.data is not None
        assert build_response.data.run.status == "blocked"
        assert build_response.data.run.stage == "static_build_not_implemented"

    runs_response = get_export_runs(None)
    assert runs_response.ok is True
    assert runs_response.meta.action == "list"
    assert runs_response.data is not None
    assert len(runs_response.data.items) >= 1
    print("export endpoint contract checks passed")


if __name__ == "__main__":
    main()
