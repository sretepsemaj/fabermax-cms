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
    os.environ["FABERMAX_DEPLOY_KEY_ROOT"] = str(data_dir / "secrets" / "ssh")

    from app.api.endpoints.admin.export import (
        get_export_runs,
        get_export_status,
        post_export_build,
        post_export_deploy_key,
        post_export_preflight,
        post_export_publish,
    )
    from app.db import SessionLocal, init_db
    from app.models import CmsPage, Media
    from app.schemas.export import ExportBuildSettings
    from app.services.sites.context import active_site_id

    init_db()
    media_file = data_dir / "media" / "images" / "library" / "webp" / "endpoint.webp"
    media_file.parent.mkdir(parents=True)
    media_file.write_bytes(b"endpoint")

    with SessionLocal() as db:
        db.add(
            CmsPage(
            site_id=active_site_id(db),
                title="Home",
                path="/",
                template="home",
                published=True,
                show_in_nav=True,
                content_json={
                    "schema": "page.sections.v1",
                    "sections": [
                        {
                            "id": "hero-test",
                            "type": "hero",
                            "layout": "hero.centered",
                            "content": {
                                "headline": "Home",
                                "image": {
                                    "source": "path",
                                    "path": "/media/images/library/webp/endpoint.webp",
                                    "alt": "Endpoint",
                                    "link": {"href": "/about"},
                                },
                            },
                        }
                    ],
                },
            )
        )
        db.add(
            CmsPage(
            site_id=active_site_id(db),
                title="About",
                path="/about",
                template="content",
                published=True,
                show_in_nav=True,
                content_json={"schema": "page.sections.v1", "sections": []},
            )
        )
        db.add(
            Media(
            site_id=active_site_id(db),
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
        assert status_response.data.repo_connection.owner == "wendyfostercreative"
        assert status_response.data.repo_connection.repo == "wendyfostercreative-site"
        assert status_response.data.repo_connection.remote_url == "git@github.com:wendyfostercreative/wendyfostercreative-site.git"
        assert status_response.data.repo_connection.deploy_key.configured is False
        assert status_response.data.repo_connection.deploy_key.private_key_path.endswith("/wendyfostercreative-site/id_ed25519")
        assert status_response.data.repo_connection.deploy_key.public_key is None
        assert status_response.data.repo_connection.ready_for_push is False

        blocked_publish = post_export_publish(None)
        assert blocked_publish.ok is True
        assert blocked_publish.meta.action == "publish"
        assert blocked_publish.data is not None
        assert blocked_publish.data.result.status == "blocked"
        assert blocked_publish.data.result.message == "Export not built yet"

        key_response = post_export_deploy_key(None)
        assert key_response.ok is True
        assert key_response.meta.action == "create"
        assert key_response.data is not None
        connection = key_response.data.connection
        assert connection.deploy_key.configured is True
        assert connection.deploy_key.public_key
        assert connection.deploy_key.public_key.startswith("ssh-ed25519 ")
        assert connection.deploy_key.fingerprint
        assert connection.ready_for_push is True
        assert Path(connection.deploy_key.private_key_path).is_file()
        assert Path(connection.deploy_key.public_key_path).is_file()
        assert oct(Path(connection.deploy_key.private_key_path).stat().st_mode & 0o777) == "0o600"
        assert oct(Path(connection.deploy_key.private_key_path).parent.stat().st_mode & 0o777) == "0o700"

        refreshed_status = get_export_status(None, db)
        assert refreshed_status.data is not None
        assert refreshed_status.data.repo_connection.deploy_key.configured is True
        assert refreshed_status.data.repo_connection.deploy_key.public_key == connection.deploy_key.public_key
        public_key = refreshed_status.data.repo_connection.deploy_key.public_key
        assert public_key is not None
        assert "PRIVATE KEY" not in public_key

        preflight_response = post_export_preflight(None, db)
        assert preflight_response.ok is True
        assert preflight_response.meta.action == "preflight"
        assert preflight_response.data is not None
        assert preflight_response.data.summary.published_page_count == 2

        build_response = post_export_build(ExportBuildSettings(public_site_url="https://example.github.io", base_path="/portfolio"), None, db)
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
        repo_index = (workspace / "repo" / "index.html").read_text(encoding="utf-8")
        assert 'href="/portfolio/about' in repo_index
        assert 'src="/portfolio/media/images/library/webp/endpoint.webp"' in repo_index
        assert '/portfolio/_astro/' in repo_index
        assert (workspace / "repo" / "about" / "index.html").is_file()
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
