"""Original architectural illustrations, drawn locally; no downloaded assets.

Stylised concepts only, not photographs or technical construction drawings.
The deterministic generator is retained when a disposable demo is deleted.
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

ASSET_ALTS = {
    "roofline": "Original architectural illustration of a pale house with a slate roof and courtyard; not a completed project.",
    "detail": "Original illustration of a terracotta roof and a small skylight; a concept, not a repair photograph.",
    "materials": "Original illustration of layered roof forms in slate and warm clay; not a construction specification.",
}

SIZE = (1400, 1600)


def illustration(kind: str) -> Image.Image:
    if kind not in ASSET_ALTS:
        raise ValueError("Unknown roofing illustration")
    background = {"roofline": (231, 226, 213), "detail": (230, 218, 202), "materials": (216, 223, 218)}[kind]
    image = Image.new("RGB", SIZE, background)
    draw = ImageDraw.Draw(image)
    # A quiet paper gradient, with architectural grid marks rather than stock photography.
    for y in range(SIZE[1]):
        shift = int(10 * y / SIZE[1])
        draw.line((0, y, SIZE[0], y), fill=tuple(max(0, c - shift) for c in background))
    for x in range(100, 1400, 120):
        draw.line((x, 100, x, 1490), fill=tuple(c - 12 for c in background), width=1)
    for y in range(100, 1500, 120):
        draw.line((80, y, 1320, y), fill=tuple(c - 12 for c in background), width=1)
    draw.ellipse((280, 1120, 1240, 1410), fill="#c9c6b9")

    def point(x: float, y: float, z: float) -> tuple[float, float]:
        return (600 + (x - y) * 76, 870 + (x + y) * 39 - z * 88)

    def polygon(vertices: list[tuple[float, float, float]], color: str) -> None:
        draw.polygon([point(*v) for v in vertices], fill=color)

    def line(a: tuple[float, float, float], b: tuple[float, float, float], color: str, width: int = 3) -> None:
        draw.line((point(*a), point(*b)), fill=color, width=width)

    # Raised courtyard plinth.
    polygon([(-0.7, -0.5, 0), (6.7, -0.5, 0), (6.7, 4.8, 0), (-0.7, 4.8, 0)], "#d6cdbb")
    if kind == "materials":
        for z, color, edge in [(1, "#c6b596", "#a39479"), (2.2, "#a45138", "#783d2c"), (3.4, "#425556", "#283c3e")]:
            polygon([(0, 0, z), (6, 0, z), (6, 4, z), (0, 4, z)], color)
            polygon([(0, 4, z), (6, 4, z), (6, 4, z - 0.2), (0, 4, z - 0.2)], edge)
            for y in range(1, 8):
                line((0, y / 2, z), (6, y / 2, z), edge, 2)
    else:
        # Two plaster faces, a gable and a pair of roof planes.
        polygon([(6, 0, 0), (6, 4, 0), (6, 4, 3), (6, 0, 3)], "#cbbda5")
        polygon([(0, 4, 0), (6, 4, 0), (6, 4, 3), (3, 4, 5), (0, 4, 3)], "#f0e9da")
        light, dark, seam = ("#687b79", "#354b4e", "#86938d") if kind == "roofline" else ("#c17a53", "#914a32", "#d09a6c")
        polygon([(-0.2, -0.2, 3), (3, -0.2, 5.1), (3, 4.2, 5.1), (-0.2, 4.2, 3)], light)
        polygon([(3, -0.2, 5.1), (6.2, -0.2, 3), (6.2, 4.2, 3), (3, 4.2, 5.1)], dark)
        for n in range(1, 16):
            y = -0.2 + n * 4.4 / 16
            line((3, y, 5.1), (6.2, y, 3), seam, 2)
            line((-0.2, y, 3), (3, y, 5.1), seam, 2)
        line((3, -0.2, 5.1), (3, 4.2, 5.1), "#d1c4a8", 6)
        # Deep-set door and glazing on the front gable.
        polygon([(2.4, 4.01, 0), (3.65, 4.01, 0), (3.65, 4.01, 2.35), (2.4, 4.01, 2.35)], "#263b3c")
        polygon([(0.65, 4.02, 1.1), (1.8, 4.02, 1.1), (1.8, 4.02, 2.35), (0.65, 4.02, 2.35)], "#7f9b98")
        polygon([(4.3, 4.02, 1.1), (5.4, 4.02, 1.1), (5.4, 4.02, 2.35), (4.3, 4.02, 2.35)], "#7f9b98")
        line((3.45, 4.03, 1.1), (3.45, 4.03, 1.5), "#ddbc84", 4)
        # Rooflight is illustrative, not a specification.
        polygon([(4, 1.2, 4.47), (5, 1.2, 3.82), (5, 2.5, 3.82), (4, 2.5, 4.47)], "#d5c6a8")
        polygon([(4.1, 1.32, 4.44), (4.85, 1.32, 3.95), (4.85, 2.36, 3.95), (4.1, 2.36, 4.44)], "#91adab")
    # Stylised planting provides scale without implying a real property.
    for x, y, radius in [(220, 1020, 70), (1130, 1020, 55), (1120, 1100, 65)]:
        draw.line((x, y, x, y + 160), fill="#746c4e", width=9)
        draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill="#727f60")
        draw.ellipse((x - radius, y - radius, x + radius * 0.45, y + radius * 0.4), fill="#8d9976")
    # Editorial registration marks; no embedded words or fictitious claims.
    draw.line((100, 120, 180, 120), fill="#67766d", width=3)
    draw.line((100, 120, 100, 200), fill="#67766d", width=3)
    draw.line((1220, 1480, 1300, 1480), fill="#67766d", width=3)
    draw.line((1300, 1400, 1300, 1480), fill="#67766d", width=3)
    return image


def demo_media() -> list[dict]:
    return [{"id": index, "media_type": "image", "media_role": "content_image", "file_path": f"/demo-assets/{key}.png",
             "title": key, "alt_text": alt, "width": SIZE[0], "height": SIZE[1]} for index, (key, alt) in enumerate(ASSET_ALTS.items(), 1)]


def write_assets(public_dir: Path) -> None:
    folder = public_dir / "demo-assets"
    folder.mkdir(parents=True, exist_ok=True)
    for key in ASSET_ALTS:
        illustration(key).save(folder / f"{key}.png", optimize=True)
    # A real social-image aspect ratio, still explicitly illustrative.
    cover = illustration("roofline")
    cover = cover.crop((0, 380, 1400, 1115)).resize((1200, 630), Image.Resampling.LANCZOS)
    cover.save(folder / "share.png", optimize=True)
    (folder / "README.txt").write_text(
        "Original FaberMax architectural illustrations generated by site_demos/illustrations.py.\n"
        "Fictional concepts, not photographs, customer projects or construction specifications.\n"
        "No external assets or source-site content were used. Retain the generator with the design library.\n"
    )
