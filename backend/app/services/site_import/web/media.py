"""Local review copies of public source images; never hotlink the old site."""
from __future__ import annotations

import hashlib
import io
import json
from pathlib import Path
from urllib.robotparser import RobotFileParser

from PIL import Image, ImageOps, UnidentifiedImageError

from app.services.site_import.fetch import USER_AGENT, HttpFetcher
from app.services.site_import.web.urls import guarded_opener, same_site_url


def capture_images(capture: dict, workspace: Path, *, limit: int = 100) -> dict[str, dict]:
    if not 0 <= limit <= 200:
        raise ValueError("Use an image limit between 0 and 200")
    origin = capture["source_url"]
    robots = RobotFileParser()
    robots.parse((workspace / "robots.txt").read_text().splitlines())
    fetcher = HttpFetcher(workspace / "raw", opener=guarded_opener(origin))
    urls = list(dict.fromkeys(block["image_url"] for page in capture["pages"] for block in page["blocks"]
                             if block["type"] == "image" and block.get("image_url")))
    result: dict[str, dict] = {}
    public = workspace / "public" / "source-media"
    raw_dir = workspace / "raw" / "assets"
    public.mkdir(parents=True, exist_ok=True)
    raw_dir.mkdir(parents=True, exist_ok=True)
    fetched = 0
    for url in urls:
        if same_site_url(origin, url) is None:
            result[url] = {"status": "external_origin_not_fetched"}
            continue
        if not robots.can_fetch(USER_AGENT, url):
            result[url] = {"status": "blocked_by_robots"}
            continue
        if fetched >= limit:
            result[url] = {"status": "pending_limit"}
            continue
        fetched += 1
        key = hashlib.sha256(url.encode()).hexdigest()[:20]
        try:
            body, content_type = fetcher.get_file(url)
            if not content_type or not content_type.startswith("image/"):
                raise ValueError("Source did not return an image content type")
            with Image.open(io.BytesIO(body)) as opened:
                if opened.width * opened.height > 24_000_000:
                    raise ValueError("Image pixel limit exceeded")
                img = ImageOps.exif_transpose(opened)
                img = img.convert("RGBA" if "A" in img.getbands() or "transparency" in img.info else "RGB")
                frames = getattr(opened, "n_frames", 1)
                img.thumbnail((1600, 1600))
                img.save(public / f"{key}.webp", quality=86)
            (raw_dir / f"{key}.original").write_bytes(body)
            result[url] = {"status": "local", "path": f"/source-media/{key}.webp", "width": img.width, "height": img.height,
                           "sha256": hashlib.sha256(body).hexdigest(), "content_type": content_type,
                           "source_frames": frames, "review_note": "First frame only" if frames > 1 else ""}
        except (OSError, ValueError, RuntimeError, UnidentifiedImageError, Image.DecompressionBombError) as exc:
            result[url] = {"status": "failed", "error": str(exc)}
    (workspace / "images.json").write_text(json.dumps(result, indent=2))
    return result
