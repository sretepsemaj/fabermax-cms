"""Actual CMS pages in Chromium; screenshots plus responsive smoke checks."""
from __future__ import annotations

import json
from pathlib import Path

from app.cms.demos.roofing import PAGES
from app.services.site_demos.serve import local_server

_LOAD_IMAGES = """async () => {
    for (const image of document.images) image.loading = 'eager';
    await Promise.all([...document.images].map(img => img.decode().catch(() => null)));
    await document.fonts.ready;
}"""


def screenshot_demo(dist: Path, output: Path) -> dict:
    from playwright.sync_api import sync_playwright

    output.mkdir(parents=True, exist_ok=True)
    results = []
    with local_server(dist) as origin, sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            for width in (390, 1280):
                page = browser.new_page(viewport={"width": width, "height": 900}, reduced_motion="reduce")
                for path in PAGES:
                    page.goto(origin + path, wait_until="networkidle")
                    page.evaluate(_LOAD_IMAGES)
                    facts = page.evaluate("""() => ({
                        overflow: document.documentElement.scrollWidth > innerWidth,
                        broken_images: [...document.images].filter(i => !i.naturalWidth).length,
                        h1_count: document.querySelectorAll('h1').length,
                        forms: document.querySelectorAll('form').length
                    })""")
                    portfolio = page.locator('[data-variant="editorial"] .photos-list')
                    if portfolio.count():
                        facts["portfolio"] = portfolio.evaluate("""el => {
                            const cards = [...el.querySelectorAll('.photos-item')];
                            const boxes = cards.map(c => c.getBoundingClientRect());
                            const readable = cards.every(c => c.querySelector('.photos-title')?.textContent.trim()
                                && c.querySelector('.photos-caption')?.textContent.trim() && c.querySelector('a[href]'));
                            const wholeImages = [...el.querySelectorAll('img')].every(i => getComputedStyle(i).objectFit === 'contain');
                            const layout = boxes.length < 2 || (innerWidth >= 1024 ? boxes[0].width > boxes[1].width
                                : boxes.every((box, i) => i === 0 || box.top > boxes[i - 1].top));
                            return readable && wholeImages && layout;
                        }""")
                    name = path.strip("/").replace("/", "-") or "home"
                    page.screenshot(path=str(output / f"{name}-{width}.png"), full_page=True, animations="disabled")
                    # Real details disclosure, keyboard operation, not just a styled question.
                    summary = page.locator("[data-slot-section] details summary").first
                    if summary.count():
                        summary.focus()
                        page.keyboard.press("Enter")
                        facts["faq_opens"] = summary.evaluate("el => el.parentElement.open")
                    menu = page.locator('header details.menu')
                    if menu.is_visible():
                        menu.locator('summary').focus()
                        page.keyboard.press("Enter")
                        opened = menu.evaluate("el => el.open")
                        page.keyboard.press("Enter")
                        facts["mobile_menu"] = opened and not menu.evaluate("el => el.open")
                    results.append({"path": path, "width": width, **facts})
                page.close()
        finally:
            browser.close()
    report = {"pages": results, "passed": all(
        not r["overflow"] and not r["broken_images"] and r["h1_count"] == (0 if r['path'] == '/' else 1) and not r["forms"] and r.get("faq_opens", True) and r.get("mobile_menu", True) and r.get("portfolio", True)
        for r in results
    )}
    (output / "checks.json").write_text(json.dumps(report, indent=2))
    if not report["passed"]:
        raise ValueError(f"Browser checks failed; see {output / 'checks.json'}")
    return report
