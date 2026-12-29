from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from PIL import Image


def run(command: list[str], *, cwd: Path) -> None:
    result = subprocess.run(command, cwd=cwd, text=True, capture_output=True, timeout=20, check=False)
    if result.returncode != 0:
        raise AssertionError(result.stdout + result.stderr)


def main() -> None:
    root = Path(tempfile.mkdtemp(prefix="cms-export-publish-"))
    data_dir = root / "data"
    remote = root / "customer.git"
    os.environ["DATA_DIR"] = str(data_dir)
    os.environ["DB_PATH"] = str(data_dir / "app.db")
    os.environ["DATABASE_URL"] = f"sqlite:///{data_dir / 'app.db'}"
    os.environ["FABERMAX_DEPLOY_KEY_ROOT"] = str(root / "secrets" / "ssh")

    from app.api.endpoints.admin.export import (
        post_export_build,
        post_export_deploy_key,
        post_export_publish,
    )
    from app.db import SessionLocal, init_db
    from app.models import CmsPage, Media, SitePublishTarget
    from app.schemas.export import ExportBuildSettings
    from app.services.sites.context import active_site_id

    run(["git", "init", "--bare", str(remote)], cwd=root)
    media_file = data_dir / "media" / "images" / "library" / "webp" / "publish.webp"
    media_file.parent.mkdir(parents=True)
    Image.new('RGB', (16, 12), 'teal').save(media_file)
    expected_media = media_file.read_bytes()

    init_db()
    with SessionLocal() as db:
        blocked = post_export_publish(None, db)
        assert blocked.ok is True
        assert blocked.data is not None
        assert blocked.data.result.status == "blocked"
        assert "Export not built yet" in blocked.data.result.message

        db.add(CmsPage(site_id=active_site_id(db), title="Home", path="/", template="home", published=True, show_in_nav=True, content_json={"schema": "page.sections.v1", "sections": []}))
        db.add(CmsPage(site_id=active_site_id(db), title="Studies", path="/work/studies", template="media",
                       published=True, show_in_nav=True, content_json={"schema": "page.sections.v1", "sections": []}))
        db.add(Media(site_id=active_site_id(db), file_key="publish", media_type="image", media_role="media_image",
                     status="published", file_path="/media/images/library/webp/publish.webp", slug="publish", title="Publish",
                     collection="work", category="studies", is_featured=True, width=16, height=12, alt_text="Teal study"))
        # Each site publishes to its own target, stored in the database.
        target = SitePublishTarget(
            site_id=active_site_id(db), owner="synthetic", repo="publish-site", remote_url=str(root / "missing.git")
        )
        db.add(target)
        db.commit()
        post_export_deploy_key(None, db)
        build = post_export_build(ExportBuildSettings(public_site_url="https://example.test"), None, db)
        assert build.data is not None
        workspace = Path(build.data.run.output_path or "")
        assert (workspace / "repo" / "index.html").is_file()

        remote_blocked = post_export_publish(None, db)
        assert remote_blocked.data is not None
        assert remote_blocked.data.result.status == "blocked"
        assert "Repo not ready for push" in remote_blocked.data.result.blockers

        target.remote_url = str(remote)
        db.commit()
        published = post_export_publish(None, db)
        assert published.ok is True
        assert published.data is not None
        result = published.data.result
        assert result.status in {"published", "unchanged"}
        assert result.run_id == build.data.run.id
        assert result.remote_url == str(remote)
        assert result.branch == "main"
        assert result.repo_path == str(workspace / "repo")
        assert not result.blockers

    checkout = root / "checkout"
    run(["git", "clone", "--branch", "main", str(remote), str(checkout)], cwd=root)
    assert (checkout / "index.html").is_file()
    assert (checkout / ".nojekyll").is_file()
    assert (checkout / "export-manifest.json").is_file()
    assert (checkout / "media" / "images" / "library" / "webp" / "publish.webp").read_bytes() == expected_media
    for forbidden in ["backend", "frontend", "src", "app", "node_modules", "export-src"]:
        assert not (checkout / forbidden).exists(), forbidden
    manifest = json.loads((checkout / "export-manifest.json").read_text())
    assert manifest["phase"] == "repo_shaped"
    shutil.rmtree(root)
    print("export publish tests passed")


if __name__ == "__main__":
    main()
