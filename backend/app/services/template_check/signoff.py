"""The skin's sign-off checklist (skins/picture-first/README.md), checked on the scene sheet's five screens.

What a browser can measure, on every page of the built site, on each screen:

- The screen: nothing scrolls sideways, and each scene's words are on the screen
  while the scene holds it.
- Home fills exactly one screen, with no scroll.
- Picture first: each scene is scrolled through step by step (the first three of a
  page), and the Home stage watched through one painting's turn; the words may only
  show while the picture is whole, so the picture arrives first and leaves last.
- Less motion: with the visitor's system asking for less motion, every picture and its
  words show whole, and nothing moves.

And the content fields the skin asks for: alt text on every picture (or, for a
picture in a link, words in the link that name it), a Content
section's few lines (about 40 words), pictures 2000 px on the long side. The last
item of the checklist, the live preview side by side, stays a person's to tick.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Media
from app.services.sites.context import active_site_id
from app.services.template_check.scenes import SCREENS, ScenePage
from app.services.template_check.shoot import LOAD_IMAGES, browser, served

ITEMS = {
    "screen": "Fits the screen: no sideways scroll, every scene's words on screen",
    "home": "Home fills exactly one screen, no scroll",
    "order": "Picture arrives before words, words leave before the picture",
    "still": "Less motion asked for: everything shows, nothing fades",
}
LONG_SIDE = 2000
BODY_WORDS = 40
_SCENES_A_PAGE = 3
_STEPS = 40

# One page, motion on: the screen, the Home, each scene scrolled through, the Home's clock.
_CHECK = """async ([steps, most, clockMs]) => {
  const frame = () => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done)));
  const opacity = (el) => Number(getComputedStyle(el).opacity);
  const name = (scene, at) => (scene.querySelector('h2, h3')?.textContent || scene.getAttribute('aria-label') || `scene ${at + 1}`).trim().slice(0, 60);
  const out = { sideways: document.documentElement.scrollWidth > innerWidth + 1, home: null, order: [], words: [],
    scenes: 0, moved: false, alt: 0, long: [] };
  // alt="" is right for a picture whose link names it in words beside it.
  const named = (img) => (img.getAttribute('alt') || '').trim() || (img.hasAttribute('alt') && img.closest('a')?.textContent.trim());
  out.alt = [...document.querySelectorAll('main img, .h-page img')].filter((img) => !named(img)).length;
  out.long = [...document.querySelectorAll('.c-body')].map((body) => body.textContent.trim().split(/\\s+/).length);
  if (document.querySelector('.h-page')) out.home = [document.documentElement.scrollHeight, innerHeight];
  const scenes = [...document.querySelectorAll('.g-track, .fm-dive-scene')].slice(0, most);
  for (const [at, scene] of scenes.entries()) {
    const photo = scene.querySelector('.g-photo, .fm-dive-photo');
    // A Flow scene's words are its name, shown when pointed at, tapped, or always (fm-dive-caption).
    const words = scene.querySelector('.g-words, .fm-dive-words, .fm-dive-caption');
    if (!photo || !words) continue;
    out.scenes += 1;
    const top = scene.getBoundingClientRect().top + scrollY;
    const run = Math.max(1, scene.offsetHeight - innerHeight);
    let wrong = false;
    for (let step = 0; step <= steps; step += 1) {
      scrollTo(0, top + (run * step) / steps);
      await frame();
      const [pic, said] = [opacity(photo), opacity(words)];
      if (pic < 0.99 || said < 0.99) out.moved = true;
      if (said > 0.02 && pic < 0.98) wrong = true;
      if (step === steps / 2 && words.getBoundingClientRect().bottom > innerHeight + 1) out.words.push(name(scene, at));
    }
    if (wrong) out.order.push(name(scene, at));
  }
  const stage = document.querySelector('.h-stage[data-clock]');
  if (stage) {
    out.scenes += 1;
    const end = Date.now() + clockMs;
    let wrong = false;
    while (Date.now() < end) {
      await frame();
      const slide = stage.querySelector('.h-slide[data-on]');
      const photo = slide?.querySelector('.g-photo');
      const words = slide?.querySelector('.g-words');
      if (!photo || !words) continue;
      const [pic, said] = [opacity(photo), opacity(words)];
      if (pic < 0.99 || said < 0.99) out.moved = true;
      if (said > 0.02 && pic < 0.98) wrong = true;
    }
    if (wrong) out.order.push('the Home stage');
  }
  return out;
}"""

# One page, less motion asked for: nothing marked live, every picture and its words whole.
_STILL = """() => {
  const parts = [...document.querySelectorAll('.g-photo, .g-words, .fm-dive-photo, .fm-dive-words, [data-dive-names="always"] .fm-dive-caption')];
  const faded = parts.filter((el) => el.getClientRects().length && Number(getComputedStyle(el).opacity) < 0.99).length;
  return { live: document.documentElement.hasAttribute('data-scenes-live'), faded,
    home: document.querySelector('.h-page') ? [document.documentElement.scrollHeight, innerHeight] : null };
}"""


@dataclass
class SignOff:
    """Each checklist item's problems on each screen (none: it passes); `ran`, the items measured there."""
    problems: dict[str, dict[str, list[str]]] = field(default_factory=dict)
    ran: dict[str, set[str]] = field(default_factory=dict)
    fields: list[str] = field(default_factory=list)

    def add(self, item: str, screen: str, problem: str | None = None) -> None:
        self.ran.setdefault(item, set()).add(screen)
        if problem:
            self.problems.setdefault(item, {}).setdefault(screen, []).append(problem)

    def passes(self, item: str, screen: str) -> bool | None:
        """True or False, or None when nothing on the site needed it (no Home stage, say)."""
        if screen not in self.ran.get(item, set()):
            return None
        return not self.problems.get(item, {}).get(screen)


def check_signoff(folder: Path, pages: list[ScenePage], *, clock_ms: int = 8500) -> SignOff:
    """The checklist on every page of the built site in folder, on each of the five screens."""
    result = SignOff()
    alt = 0
    long_bodies: list[int] = []
    with served(folder) as base, browser() as chromium:
        for screen, (width, height) in SCREENS.items():
            moving = chromium.new_page(viewport={"width": width, "height": height}, reduced_motion="no-preference")
            still = chromium.new_page(viewport={"width": width, "height": height}, reduced_motion="reduce")
            moved = False
            scenes = 0
            for site_page in pages:
                where = site_page.title or site_page.path
                moving.goto(f"{base}{site_page.path}", wait_until="networkidle")
                moving.evaluate(LOAD_IMAGES)
                found = moving.evaluate(_CHECK, [_STEPS, _SCENES_A_PAGE, clock_ms])
                result.add("screen", screen, f"{where}: scrolls sideways" if found["sideways"] else None)
                for words in found["words"]:
                    result.add("screen", screen, f"{where}: the words of “{words}” run off the screen")
                if found["home"]:
                    page_height, screen_height = found["home"]
                    result.add("home", screen, None if page_height == screen_height
                               else f"{where}: {page_height} px tall on a {screen_height} px screen")
                for name in found["order"]:
                    result.add("order", screen, f"{where}: “{name}” shows its words before its picture is whole")
                if found["scenes"]:
                    result.add("order", screen)
                moved = moved or found["moved"]
                scenes += found["scenes"]
                if screen == next(iter(SCREENS)):
                    alt += found["alt"]
                    long_bodies += found["long"]
                still.goto(f"{base}{site_page.path}", wait_until="networkidle")
                calm = still.evaluate(_STILL)
                problem = (f"{where}: the scenes still move" if calm["live"]
                           else f"{where}: {calm['faded']} part(s) faded" if calm["faded"] else None)
                result.add("still", screen, problem)
                if calm["home"] and calm["home"][0] != calm["home"][1]:
                    result.add("home", screen, f"{where}, less motion: {calm['home'][0]} px tall on a {calm['home'][1]} px screen")
            if scenes and not moved:
                result.add("order", screen, "nothing moved: the motion engine did not run")
            moving.close()
            still.close()
    result.fields.append("Alt text: every picture has it." if not alt else f"Alt text: {alt} picture(s) without it.")
    if long_bodies:
        over = [words for words in long_bodies if words > BODY_WORDS]
        result.fields.append(
            f"Content sections: all {len(long_bodies)} within about {BODY_WORDS} words." if not over else
            f"Content sections: {len(over)} of {len(long_bodies)} over {BODY_WORDS} words "
            f"({', '.join(str(words) for words in over)}); see whether they fit above.")
    return result


def picture_sizes_note(db: Session) -> str:
    """How many of the active site's pictures are at least LONG_SIDE px on their long side."""
    rows = db.execute(select(Media.width, Media.height).where(
        Media.site_id == active_site_id(db), Media.is_deleted.is_(False), Media.media_type == "image",
    )).all()
    sides = [max(width or 0, height or 0) for width, height in rows]
    total, largest = len(sides), max(sides, default=0)
    small = sum(1 for side in sides if side < LONG_SIDE)
    if not total:
        return "Pictures: none yet."
    if not small:
        return f"Pictures: all {total} at least {LONG_SIDE} px on the long side."
    return (f"Pictures: {small} of {total} under {LONG_SIDE} px on the long side (the largest is {largest} px); "
            "they show smaller than the skin would on a big screen, never stretched.")
