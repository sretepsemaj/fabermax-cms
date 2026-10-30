"""Comparing a run of the screenshot check with the approved pictures, picture by picture.

A picture is changed when its size differs or more than a sliver of its
pixels do (a one-pixel shimmer of text drawing is not a change). Each
changed one gets a picture of before, after, and after with the changed
pixels in red (framed in red when its size changed); report.html in the
run's folder shows them all.
"""
from __future__ import annotations

import html
from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

# A pixel counts as changed when a color channel moved more than this (of 255) ...
_PIXEL_THRESHOLD = 24
# ... and a picture when more than this share of its pixels did.
_CHANGED_SHARE = 0.0002
# Gray levels to a mask: white where a pixel moved past the threshold.
_MASK = [255 if value > _PIXEL_THRESHOLD else 0 for value in range(256)]


@dataclass
class CheckReport:
    changed: list[str] = field(default_factory=list)
    new: list[str] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)
    unchanged: int = 0

    def summary(self) -> str:
        parts = [f"{len(self.changed)} changed", f"{self.unchanged} unchanged"]
        if self.new:
            parts.append(f"{len(self.new)} new")
        if self.missing:
            parts.append(f"{len(self.missing)} missing")
        return "Screenshot check: " + ", ".join(parts)


def pictures(folder: Path) -> set[str]:
    """Every picture under `folder`, by its path inside it; the diff folder is left out."""
    if not folder.is_dir():
        return set()
    return {str(path.relative_to(folder)) for path in folder.rglob("*.png") if path.relative_to(folder).parts[0] != "diff"}


def is_changed(before: Image.Image, after: Image.Image) -> bool:
    if before.size != after.size:
        return True
    difference = ImageChops.difference(before.convert("RGB"), after.convert("RGB")).convert("L")
    moved = sum(difference.point(_MASK).histogram()[255:])
    return moved > before.width * before.height * _CHANGED_SHARE


def compare(run: Path, approved: Path) -> CheckReport:
    """Compares every picture of `run` with `approved`, writes the diff pictures and report.html."""
    report = CheckReport()
    now, then = pictures(run), pictures(approved)
    report.new = sorted(now - then)
    report.missing = sorted(then - now)
    for name in sorted(now & then):
        with Image.open(approved / name) as before, Image.open(run / name) as after:
            if is_changed(before, after):
                report.changed.append(name)
                _diff_picture(before, after, run / "diff" / name)
            else:
                report.unchanged += 1
    (run / "report.html").write_text(_report_html(report), encoding="utf-8")
    return report


def _diff_picture(before: Image.Image, after: Image.Image, target: Path) -> None:
    """Before, after, and after dimmed with the changed pixels in red, side by side."""
    before, after = before.convert("RGB"), after.convert("RGB")
    height = max(before.height, after.height)
    marked = Image.blend(after, Image.new("RGB", after.size, "white"), 0.6)
    if before.size == after.size:
        mask = ImageChops.difference(before, after).convert("L").point(_MASK)
        marked.paste(Image.new("RGB", after.size, "#e00000"), mask=mask)
    else:
        # A new size cannot be compared pixel by pixel: the whole picture is framed in red.
        ImageDraw.Draw(marked).rectangle((0, 0, after.width - 1, after.height - 1), outline="#e00000", width=6)
    gap = 16
    sheet = Image.new("RGB", (before.width + after.width * 2 + gap * 2, height), "white")
    sheet.paste(before, (0, 0))
    sheet.paste(after, (before.width + gap, 0))
    sheet.paste(marked, (before.width + after.width + gap * 2, 0))
    target.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(target)


def _report_html(report: CheckReport) -> str:
    rows = "".join(
        f'<section><h2>{html.escape(name)}</h2><p>Before, after, and the change in red.</p>'
        f'<img src="diff/{html.escape(name)}" alt="Before, after and the change for {html.escape(name)}"></section>'
        for name in report.changed
    )
    lists = "".join(
        f"<h2>{title}</h2><ul>{''.join(f'<li>{html.escape(name)}</li>' for name in names)}</ul>"
        for title, names in (("New pictures", report.new), ("Missing pictures", report.missing)) if names
    )
    return (
        "<!doctype html><meta charset='utf-8'><title>Screenshot check</title>"
        "<style>body{font-family:system-ui,sans-serif;margin:2rem;max-width:100%}img{max-width:100%;border:1px solid #ccc}"
        "section{margin-bottom:3rem}</style>"
        f"<h1>{html.escape(report.summary())}</h1>{rows or '<p>Nothing changed.</p>'}{lists}"
    )
