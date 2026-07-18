from __future__ import annotations

import json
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
        assert build_response.data.run.status == "repo_shaped"
        assert build_response.data.run.stage == "github_publish_not_implemented"
        assert build_response.data.run.output_path

        workspace = Path(build_response.data.run.output_path)
        assert (workspace / "snapshot" / "site.json").is_file()
        assert (workspace / "snapshot" / "pages.json").is_file()
        assert (workspace / "snapshot" / "media.json").is_file()
        assert (workspace / "snapshot" / "manifest.json").is_file()
        assert (workspace / "work" / "public" / "media" / "images" / "library" / "webp" / "endpoint.webp").read_bytes() == b"endpoint"
        assert (workspace / "dist" / "index.html").is_file()
        assert (workspace / "dist" / "index.html").read_text(encoding="utf-8")
        assert (workspace / "repo" / "index.html").is_file()
        assert (workspace / "repo" / ".nojekyll").is_file()
        assert (workspace / "repo" / "404.html").is_file()
        assert (workspace / "repo" / "export-manifest.json").is_file()
        assert (workspace / "repo" / "README.md").is_file()
        assert not (workspace / "repo" / "src").exists()
        assert not (workspace / "repo" / "backend").exists()
        assert not (workspace / "repo" / "frontend").exists()
        assert not (workspace / "repo" / "export-src").exists()

        repo_manifest = json.loads((workspace / "repo" / "export-manifest.json").read_text())
        assert repo_manifest["run_id"] == build_response.data.run.id
        assert repo_manifest["phase"] == "repo_shaped"
        assert repo_manifest["publish_model"]["branch"] == "main"
        assert repo_manifest["publish_model"]["github_pages_source"] == "root"
        assert repo_manifest["publish_model"]["customer_repo_is_source_of_truth"] is False

        site_snapshot = json.loads((workspace / "snapshot" / "site.json").read_text())
        pages_snapshot = json.loads((workspace / "snapshot" / "pages.json").read_text())
        media_snapshot = json.loads((workspace / "snapshot" / "media.json").read_text())
        manifest_snapshot = json.loads((workspace / "snapshot" / "manifest.json").read_text())
        assert "site_profile" in site_snapshot
        assert "site_config" in site_snapshot
        assert "header_nav" in site_snapshot
        assert "footer" in site_snapshot
        assert pages_snapshot["items"][0]["path"] == "/"
        assert media_snapshot["items"][0]["file_path"] == "/media/images/library/webp/endpoint.webp"
        assert manifest_snapshot["run_id"] == build_response.data.run.id
        assert manifest_snapshot["phase"] == "snapshot_and_media_copy"

    runs_response = get_export_runs(None)
    assert runs_response.ok is True
    assert runs_response.meta.action == "list"
    assert runs_response.data is not None
    assert len(runs_response.data.items) >= 1
    print("export endpoint contract checks passed")


if __name__ == "__main__":
    main()
