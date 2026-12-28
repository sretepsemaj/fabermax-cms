"""Browser smoke checks with an explicit ban on outgoing preview requests."""
from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import urlsplit

from app.services.site_demos.serve import local_server


def review_in_browser(dist: Path, paths: list[str], output: Path) -> dict:
    from playwright.sync_api import sync_playwright

    output.mkdir(parents=True, exist_ok=True)
    rows, outgoing = [], []
    with local_server(dist) as origin, sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            for width in (390, 1280):
                page = browser.new_page(viewport={"width": width, "height": 900}, reduced_motion="reduce")

                def route_request(route):
                    if urlsplit(route.request.url).netloc != urlsplit(origin).netloc:
                        outgoing.append(route.request.url)
                        route.abort()
                    else:
                        route.continue_()

                page.route("**/*", route_request)
                for path in paths:
                    page.goto(origin + path, wait_until="networkidle")
                    page.evaluate("""async () => {
                        for (const i of document.images) i.loading='eager';
                        await Promise.all([...document.images].map(i=>i.decode().catch(()=>null)));
                        await document.fonts.ready;
                    }""")
                    facts = page.evaluate("""() => ({
                        overflow: document.documentElement.scrollWidth > innerWidth,
                        broken_images: [...document.images].filter(i=>!i.naturalWidth).length,
                        h1_count: document.querySelectorAll('h1').length,
                        forms: document.querySelectorAll('form,iframe').length
                    })""")
                    name = path.strip("/").replace("/", "-") or "home"
                    page.screenshot(path=str(output / f"{name}-{width}.png"), full_page=True, animations="disabled")
                    question = page.locator('[data-slot-section] details summary').first
                    if question.count():
                        question.focus()
                        page.keyboard.press("Enter")
                        facts["faq_opens"] = question.evaluate("el=>el.parentElement.open")
                    menu = page.locator('header details.menu')
                    if menu.is_visible():
                        menu.locator('summary').focus()
                        page.keyboard.press("Enter")
                        opened = menu.evaluate("el=>el.open")
                        page.keyboard.press("Enter")
                        facts["mobile_menu"] = opened and not menu.evaluate("el=>el.open")
                    rows.append({"path": path, "width": width, **facts})
                page.close()
        finally:
            browser.close()
    report = {"cases": rows, "outgoing_requests": outgoing, "passed": not outgoing and all(
        not row["overflow"] and not row["broken_images"] and row["h1_count"] == (0 if row['path'] == '/' else 1) and not row["forms"]
        and row.get("faq_opens", True) and row.get("mobile_menu", True) for row in rows
    )}
    (output / "checks.json").write_text(json.dumps(report, indent=2))
    if not report["passed"]:
        raise ValueError("Browser checks failed; see screenshots/checks.json")
    return report
