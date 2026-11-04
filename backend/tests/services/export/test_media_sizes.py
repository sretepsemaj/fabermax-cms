from __future__ import annotations

from pathlib import Path

from PIL import Image

from app.services.export.media import copy_media_urls


def test_export_copies_a_pictures_sizes_with_it(tmp_path: Path) -> None:
    media_root = tmp_path / "media"
    main = media_root / "sites" / "abc" / "images" / "library" / "webp" / "bowl.webp"
    main.parent.mkdir(parents=True)
    Image.new("RGB", (2000, 1000)).save(main, format="WEBP")
    public_root = tmp_path / "public"

    issues = copy_media_urls({"/media/sites/abc/images/library/webp/bowl.webp"}, public_root=public_root, media_root=media_root)

    assert issues == []
    sizes = public_root / "media" / "sites" / "abc" / "images" / "library" / "sizes"
    assert sorted(path.name for path in sizes.iterdir()) == ["bowl-1280.webp", "bowl-640.webp"]
