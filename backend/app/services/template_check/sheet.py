"""The scene sheet: one page with every scene of a site, a row each, phone, tablet and laptop side by side.

The pictures are inside the page (data: addresses), so the one file can be
opened anywhere or shared as it is. Tap a picture to see it full size.

With picks (the scene catalog), each scene has a box to tick and a bar keeps
count up to PICKS, with a button that copies the picked names to paste back.
"""
from __future__ import annotations

import base64
import html
from pathlib import Path

from app.services.template_check.scenes import SCREENS, SceneShot

_STYLE = """
:root { --wall: #f6f6f4; --ink: #1d1d1b; --muted: #67655f; --line: #dddbd5; --card: #ffffff;
  --ui: "Jost", "Avenir Next", "Segoe UI", system-ui, sans-serif; --display: "Cormorant Garamond", Georgia, serif; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --wall: #141413; --ink: #ecebe7; --muted: #a19e97; --line: #2b2a28; --card: #1d1c1b; color-scheme: dark; } }
:root[data-theme="dark"] { --wall: #141413; --ink: #ecebe7; --muted: #a19e97; --line: #2b2a28; --card: #1d1c1b; color-scheme: dark; }
body { background: var(--wall); color: var(--ink); font-family: var(--ui); line-height: 1.5;
  padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); padding-block: 2rem 4rem; }
header, section { max-width: 76rem; margin-inline: auto; }
header { display: grid; gap: 0.4rem; margin-bottom: 2rem; }
.eyebrow { margin: 0; font-size: 0.75rem; letter-spacing: 0.14em; text-transform: uppercase; color: var(--muted); }
h1 { margin: 0; font-family: var(--display); font-weight: 500; font-size: clamp(2rem, 1.4rem + 2.5vw, 3rem); line-height: 1.05; text-wrap: balance; }
header p { margin: 0; color: var(--muted); max-width: 40rem; }
h2 { font-family: var(--display); font-weight: 500; font-size: 1.6rem; margin: 2.5rem 0 0.75rem; border-top: 1px solid var(--line); padding-top: 1.25rem; }
h2 small { font-family: var(--ui); font-size: 0.875rem; color: var(--muted); margin-left: 0.5rem; }
.scene { display: grid; gap: 0.5rem; margin-bottom: 1.75rem; }
.scene h3 { margin: 0; font-size: 0.9375rem; font-weight: 500; }
.row { display: flex; gap: 0.75rem; overflow-x: auto; padding-bottom: 0.25rem; }
figure { margin: 0; display: grid; gap: 0.3rem; flex: none; }
figcaption { font-size: 0.75rem; letter-spacing: 0.08em; text-transform: uppercase; color: var(--muted); }
figure button { padding: 0; border: 1px solid var(--line); border-radius: 6px; background: var(--card); cursor: zoom-in; overflow: hidden; }
figure button:focus-visible { outline: 2px solid var(--ink); outline-offset: 2px; }
figure img { display: block; height: 300px; width: auto; max-width: none; }
.missing { height: 300px; display: grid; place-items: center; border: 1px dashed var(--line); border-radius: 6px; color: var(--muted); font-size: 0.8125rem; padding-inline: 1rem; }
.view { position: fixed; inset: 0; z-index: 20; background: color-mix(in srgb, var(--wall) 94%, transparent); display: grid; place-items: center; padding: max(16px, env(safe-area-inset-top, 0px)) 16px 16px; cursor: zoom-out; border: 0; width: 100%; }
.view[hidden] { display: none; }
.scene-head { display: flex; flex-wrap: wrap; align-items: baseline; gap: 0.25rem 1rem; }
.scene-head p { margin: 0; flex-basis: 100%; color: var(--muted); font-size: 0.875rem; max-width: 46rem; }
.pick { display: inline-flex; align-items: center; gap: 0.4rem; font-size: 0.875rem; cursor: pointer; min-height: 44px; }
.pick input { width: 1.15rem; height: 1.15rem; accent-color: var(--ink); }
.scene:has(.pick input:checked) h3::after { content: " · picked"; color: var(--muted); font-weight: 400; }
body:has(.picks) { padding-bottom: 8rem; }
.picks { position: fixed; inset: auto 0 0; z-index: 15; display: flex; flex-wrap: wrap; align-items: center; gap: 0.5rem 1rem;
  background: var(--card); border-top: 1px solid var(--line);
  padding: 0.75rem max(16px, env(safe-area-inset-right, 0px)) calc(0.75rem + env(safe-area-inset-bottom, 0px)) max(16px, env(safe-area-inset-left, 0px)); }
.picks strong { font-weight: 500; }
.picks button { font: 500 0.875rem/1 var(--ui); color: var(--wall); background: var(--ink); border: 0; border-radius: 999px; padding: 0.7rem 1rem; cursor: pointer; }
.picks button:focus-visible { outline: 2px solid var(--ink); outline-offset: 2px; }
.picks p { margin: 0; flex-basis: 100%; font-size: 0.8125rem; color: var(--muted); user-select: all; }
.view img { max-width: 100%; max-height: 92vh; width: auto; height: auto; box-shadow: 0 10px 40px color-mix(in srgb, var(--ink) 25%, transparent); }
"""

_SCRIPT = """
const view = document.getElementById('view');
document.addEventListener('click', (event) => {
  const open = event.target.closest('figure button');
  if (open) { view.querySelector('img').src = open.querySelector('img').src; view.hidden = false; return; }
  if (event.target.closest('#view')) view.hidden = true;
});
document.addEventListener('keydown', (event) => { if (event.key === 'Escape') view.hidden = true; });
"""


def _picture(path: Path | None, screen: str, label: str) -> str:
    width, height = SCREENS[screen]
    caption = f"<figcaption>{screen} · {width}×{height}</figcaption>"
    if path is None or not path.is_file():
        return f'<figure>{caption}<div class="missing">Not on this screen</div></figure>'
    data = base64.b64encode(path.read_bytes()).decode()
    alt = html.escape(f"{label}, {screen}")
    return (f'<figure>{caption}<button type="button" aria-label="Show {alt} full size">'
            f'<img src="data:image/jpeg;base64,{data}" alt="{alt}" width="{round(width * 300 / height)}" height="300">'
            "</button></figure>")


PICKS = 10

_PICK_SCRIPT = """
const boxes = [...document.querySelectorAll('[data-pick]')];
const count = document.getElementById('pick-count');
const list = document.getElementById('pick-list');
const KEY = 'scene-picks';
try { const saved = JSON.parse(localStorage.getItem(KEY) || '[]'); boxes.forEach((box) => { box.checked = saved.includes(box.dataset.pick); }); } catch {}
function update() {
  const picked = boxes.filter((box) => box.checked).map((box) => box.dataset.pick);
  count.textContent = `${picked.length} of ${PICKS} picked`;
  list.textContent = picked.length ? `My scenes: ${picked.join('; ')}` : 'Tick the scenes you want to keep.';
  try { localStorage.setItem(KEY, JSON.stringify(picked)); } catch {}
}
boxes.forEach((box) => box.addEventListener('change', update));
document.getElementById('pick-copy').addEventListener('click', async (event) => {
  const button = event.currentTarget;
  try { await navigator.clipboard.writeText(list.textContent); button.textContent = 'Copied'; }
  catch { getSelection().selectAllChildren(list); button.textContent = 'Selected: copy it'; }
  setTimeout(() => { button.textContent = 'Copy my picks'; }, 2000);
});
update();
"""


def sheet_html(
    site_name: str, taken: str, shots: list[SceneShot], titles: dict[str, str],
    *, picks: bool = False, notes: dict[str, str] | None = None,
) -> str:
    """The whole sheet as one page; titles maps a page's path to its title.

    picks adds a box to each scene and the count bar; notes maps a scene's label to a line under it.
    """
    parts = [
        f"<title>{html.escape(site_name)} Scene Sheet</title>",
        '<meta name="claude:viewport-fit-sides" content="cover">',
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@500&family=Jost:wght@400;500&display=swap">',
        f"<style>{_STYLE}</style>",
        "<header>",
        f'<p class="eyebrow">FaberMax · {"Scene catalog" if picks else "Scene sheet"} · {html.escape(taken)}</p>',
        f"<h1>{html.escape(site_name)}</h1>",
        (f"<p>Every kind of scene FaberMax has, each in its first look, on a phone, a tablet and a laptop. "
         f"Tick the {PICKS} you want every Style built from, then copy your picks and paste them to Claude.</p>"
         if picks else
         "<p>Every scene of the site where it holds still, on a phone, a tablet and a laptop. "
         "Look across each row: the three should feel like one design. Tap a picture to see it full size.</p>"),
        "</header>",
    ]
    page = None
    for shot in shots:
        if shot.page != page:
            if page is not None:
                parts.append("</section>")
            page = shot.page
            parts.append(f"<section><h2>{html.escape(titles.get(page, page))}<small>{html.escape(page)}</small></h2>")
        pictures = "".join(_picture(shot.pictures.get(screen), screen, shot.label) for screen in SCREENS)
        name = shot.label.split(" · ")[0]
        pick = (f'<label class="pick"><input type="checkbox" data-pick="{html.escape(name)}"> Pick</label>' if picks else "")
        note = (notes or {}).get(shot.label)
        line = f"<p>{html.escape(note)}</p>" if note else ""
        parts.append(f'<div class="scene"><div class="scene-head"><h3>{html.escape(shot.label)}</h3>{pick}{line}</div>'
                     f'<div class="row">{pictures}</div></div>')
    if page is not None:
        parts.append("</section>")
    parts.append('<button class="view" id="view" type="button" hidden aria-label="Close"><img alt=""></button>')
    parts.append(f"<script>{_SCRIPT}</script>")
    if picks:
        parts.append('<div class="picks" role="status"><strong id="pick-count"></strong>'
                     '<button type="button" id="pick-copy">Copy my picks</button><p id="pick-list"></p></div>')
        parts.append(f"<script>const PICKS = {PICKS};{_PICK_SCRIPT}</script>")
    return "\n".join(parts)
