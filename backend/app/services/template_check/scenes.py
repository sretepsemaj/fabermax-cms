"""The scene sheet's pictures: every scene of a real site on a phone, a tablet and a laptop.

Unlike the screenshot check, motion is on: each picture is taken where the
scene holds still (a scroll-in scene halfway into its hold, with its words;
any other section with its top under the header, after it has arrived), the
moment a visitor judges it by. The site is built as it is published, so the
header, the footer and every page look as they will.

Which scenes: every section of the home and of each content page, the first
two store pages, one piece's own page, and the footer.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.cms.screens import SCREEN_SIZES
from app.cms.slot_layouts.builtin import BUILTIN_LAYOUTS
from app.models import CmsPage
from app.services.sites.context import active_site_id
from app.services.template_check.shoot import LOAD_IMAGES, browser, served

# Each screen's name and size, as visitors hold them (defined once, app/cms/screens.py).
SCREENS = SCREEN_SIZES
STORE_PAGES = 2
# How long an arriving section takes to settle before its picture.
_SETTLE_MS = 1200

FOOTER = "footer"
PAGE_TOP = "page"


@dataclass(frozen=True)
class Scene:
    """One scene: a section of a page (its id), the page's top, or the footer."""

    label: str
    target: str


@dataclass
class ScenePage:
    path: str
    title: str
    scenes: list[Scene]


@dataclass
class SceneShot:
    page: str
    label: str
    pictures: dict[str, Path] = field(default_factory=dict)


def _section_label(section: dict[str, Any]) -> str:
    layout = BUILTIN_LAYOUTS.get(str(section.get("layout") or ""))
    if layout is None:
        return str(section.get("layout") or section.get("type") or "Section")
    variant = str((section.get("settings") or {}).get("variant") or "")
    look = next((item.label for item in layout.variants if item.key == variant), "")
    return f"{layout.label} · {look}" if look else layout.label


def _slot_scenes(content: dict[str, Any]) -> list[Scene]:
    return [
        Scene(_section_label(section), str(section["id"]))
        for section in content.get("sections") or []
        if isinstance(section, dict) and section.get("type") == "slot_section" and section.get("id")
    ]


def scene_pages_db(db: Session, folder: Path, *, only: str | None = None) -> list[ScenePage]:
    """The active site's scenes, page by page, for a build in folder; `only`, one page's sections alone."""
    query = select(CmsPage).where(CmsPage.site_id == active_site_id(db), CmsPage.published.is_(True))
    if only is not None:
        query = query.where(CmsPage.path == only)
    rows = db.execute(query.order_by(CmsPage.path)).scalars().all()
    rows = sorted(rows, key=lambda row: (row.path != "/", row.path))
    pages: list[ScenePage] = []
    stores = 0
    piece: str | None = None
    for row in rows:
        content = row.content_json if isinstance(row.content_json, dict) else {}
        if row.template == "media":
            if stores >= STORE_PAGES:
                continue
            stores += 1
            layout = str((content.get("display") or {}).get("layout_variant") or "grid")
            pages.append(ScenePage(row.path, row.title, [Scene(f"Store page · {layout}", PAGE_TOP)]))
            piece = piece or _first_piece(folder, row.path)
            continue
        scenes = _slot_scenes(content) or [Scene("Page", PAGE_TOP)]
        if row.path == "/" and only is None:
            scenes.append(Scene("Footer", FOOTER))
        pages.append(ScenePage(row.path, row.title, scenes))
    if piece and only is None:
        pages.append(ScenePage(piece, "A piece", [Scene("Piece page", PAGE_TOP)]))
    return pages


def _first_piece(folder: Path, store_path: str) -> str | None:
    store = folder / store_path.strip("/")
    for child in sorted(store.glob("*/index.html")):
        page = child.parent
        if not any(page.glob("*/index.html")):  # a piece has no pages under it
            return "/" + page.relative_to(folder).as_posix() + "/"
    return None


# Where a scene holds still, as a scroll position (null when it is not on the page).
_HOLD = """([kind, id]) => {
    const header = document.querySelector('.header-nav-root.sticky');
    const under = header ? header.offsetHeight : 0;
    if (kind === 'footer') return document.documentElement.scrollHeight - innerHeight;
    const el = kind === 'page'
        ? document.querySelector('main .fm-dive, main .fm-grid, main .drawer-grid, main') : document.querySelector(`[data-slot-section="${id}"]`);
    if (!el) return null;
    const scene = el.querySelector('.fm-dive-scene');
    const top = (scene || el).getBoundingClientRect().top + scrollY;
    if (scene) return top + Math.max(0, scene.offsetHeight - innerHeight) * 0.45;
    return kind === 'page' && el.tagName === 'MAIN' ? 0 : Math.max(0, top - under);
}"""


_CLOCK_HOLDS = """() => !document.querySelector('.h-stage[data-clock]')
    || ((Date.now() / 8000) % 1 > 0.45 && (Date.now() / 8000) % 1 < 0.6)"""


def shoot_scenes(folder: Path, pages: list[ScenePage], out: Path) -> list[SceneShot]:
    """Every scene at every screen, as out/<screen>/<n>.jpg; one SceneShot per scene."""
    shots = [SceneShot(page.path, scene.label) for page in pages for scene in page.scenes]
    with served(folder) as base, browser() as chromium:
        for screen, (width, height) in SCREENS.items():
            page = chromium.new_page(viewport={"width": width, "height": height}, reduced_motion="no-preference")
            number = 0
            for site_page in pages:
                page.goto(f"{base}{site_page.path}", wait_until="networkidle")
                page.evaluate(LOAD_IMAGES)
                for scene in site_page.scenes:
                    shot = shots[number]
                    number += 1
                    kind = scene.target if scene.target in (FOOTER, PAGE_TOP) else "section"
                    y = page.evaluate(_HOLD, [kind, scene.target])
                    if y is None:
                        continue
                    page.evaluate("(y) => window.scrollTo(0, y)", y)
                    page.wait_for_timeout(_SETTLE_MS)
                    # A Home stage on its clock is pictured halfway through a painting's turn.
                    page.wait_for_function(_CLOCK_HOLDS, timeout=10_000)
                    target = out / screen / f"{number:03d}.jpg"
                    target.parent.mkdir(parents=True, exist_ok=True)
                    page.screenshot(path=str(target), type="jpeg", quality=72)
                    shot.pictures[screen] = target
            page.close()
    return shots
