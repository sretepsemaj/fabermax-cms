from __future__ import annotations

from pathlib import Path

from app.services.export import builder
from app.services.export.media import copy_media_urls, iter_media_urls


def test_des_swt_1_prepared_branches_and_anchors(tmp_path: Path, monkeypatch) -> None:
    source = Path(builder.FRONTEND_ROOT)
    frontend = tmp_path / "frontend"
    import shutil

    shutil.copytree(source / "src", frontend / "src")
    monkeypatch.setattr(builder, "FRONTEND_ROOT", frontend)
    prepared = builder.prepare_static_export_src(tmp_path / "workspace")
    for name in ("index.astro", "[...path].astro", "[collection]/[category]/index.astro", "[collection]/[category]/[slug].astro"):
        original = (frontend / "src/pages" / name).read_text()
        result = (prepared / "pages" / name).read_text()
        assert "await pictureFirstResponse" in result
        if name.startswith("[collection]"):
            assert "export const prerender = false;" in original
            assert "export const prerender = true;" in result
    assert "import CmsPageRenderer from '../features/pages/public/components/CmsPageRenderer.astro';" in (
        frontend / "src/pages/[...path].astro"
    ).read_text()


def test_des_swt_1_gallery_and_section_photos_are_discovered_and_copied(tmp_path: Path) -> None:
    snapshot = {"media": [{"media_role": role, "file_path": f"/media/mary/{name}.webp"}
                          for role, name in [("media_image", "gallery"), ("page_photo", "portrait"), ("page_photo", "contact")]]}
    urls = iter_media_urls(snapshot)
    assert len(urls) == 3
    media = tmp_path / "media"
    public = tmp_path / "public"
    for url in urls:
        path = media / url.removeprefix("/media/")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(url.encode())
    assert not copy_media_urls(urls, public_root=public, media_root=media)
    for url in urls:
        assert (public / url.lstrip("/")).read_bytes() == url.encode()
