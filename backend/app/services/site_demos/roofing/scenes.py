"""Browser review of the opt-in scroll scenes and their still fallbacks."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.services.site_demos.serve import local_server

_STATE = """el => ({
    transform: getComputedStyle(el).transform,
    animation: getComputedStyle(el).animationName,
    opacity: Number(getComputedStyle(el).opacity),
    wash: Number(getComputedStyle(el.parentElement, '::before').opacity),
    wash_animation: getComputedStyle(el.parentElement, '::before').animationName,
    overflow: document.documentElement.scrollWidth > innerWidth,
    ready: Boolean(document.querySelector('[data-scene-ready]'))
})"""
_SETTLE = "async () => { await new Promise(requestAnimationFrame); await new Promise(requestAnimationFrame); }"


def _at(page: Any, position: float) -> None:
    page.evaluate("y => window.scrollTo(0, y)", position)
    page.evaluate(_SETTLE)


def _active_review(browser: Any, origin: str, output: Path, width: int) -> dict:
    page = browser.new_page(viewport={"width": width, "height": 900}, reduced_motion="no-preference")
    try:
        page.goto(origin, wait_until="networkidle")
        page.wait_for_selector("[data-scene-ready]")
        scene = page.locator(".fm-scene").nth(1)
        stage = scene.locator(":scope > section")
        box = scene.bounding_box()
        assert box is not None
        positions = {
            "enter": max(0, box["y"] - 900 * 0.85),
            "middle": box["y"] + box["height"] / 2 - 450,
            "leave": box["y"] + box["height"] - 900 * 0.15,
        }
        samples = {}
        for label, y in positions.items():
            _at(page, y)
            samples[label] = stage.evaluate(_STATE)
            samples[label]["native_scroll"] = abs(page.evaluate("scrollY") - y) < 2
            page.screenshot(path=str(output / f"scene-{label}-{width}.png"))
        # Reverse scrolling must restore the same stage, not replay a timed entrance.
        _at(page, positions["enter"])
        reverse = stage.evaluate(_STATE)
        button = page.locator("[data-scene-toggle]")
        button.click()
        paused = stage.evaluate(_STATE)
        button.click()
        resumed = stage.evaluate(_STATE)
        page.evaluate("document.body.dataset.siteMotion = 'none'")
        page.wait_for_function("!document.querySelector('[data-scene-ready]')")
        site_none = stage.evaluate(_STATE)
        page.evaluate("document.body.dataset.siteMotion = 'subtle'")
        page.wait_for_selector("[data-scene-ready]")
        page.emulate_media(reduced_motion="reduce")
        page.wait_for_function("!document.querySelector('[data-scene-ready]')")
        reduced = stage.evaluate(_STATE)
        reduced["control_hidden"] = not button.is_visible()
        page.emulate_media(reduced_motion="no-preference")
        page.wait_for_selector("[data-scene-ready]")
        scene.locator("a").first.focus()
        focused = stage.evaluate(_STATE)
        checks = {
            "scroll_linked_camera": samples["enter"]["transform"] != samples["middle"]["transform"],
            "background_dissolves": samples["enter"]["wash"] < samples["middle"]["wash"],
            "reverse_scroll": reverse["transform"] == samples["enter"]["transform"],
            "opaque_text": all(s["opacity"] == 1 for s in samples.values()),
            "no_overflow": not any(s["overflow"] for s in samples.values()),
            "native_scroll": all(s["native_scroll"] for s in samples.values()),
            "pause": paused["transform"] == "none" and paused["animation"] == "none" and paused["wash_animation"] == "none",
            "resume": resumed["animation"] == "fm-scene-camera",
            "site_none": site_none["transform"] == "none" and site_none["animation"] == "none",
            "reduced_motion": reduced["transform"] == "none" and reduced["animation"] == "none" and reduced["control_hidden"],
            "keyboard_focus_still": focused["animation"] == "none",
        }
        return {"width": width, "checks": checks, "samples": samples}
    finally:
        page.close()


def _fallback_review(browser: Any, origin: str, *, no_js: bool) -> dict:
    context = browser.new_context(java_script_enabled=not no_js, reduced_motion="no-preference")
    try:
        if not no_js:
            # Simulate the capability gate failing. The same still CSS also
            # applies in browsers whose engine lacks scroll timelines.
            context.add_init_script("""const supports = CSS.supports.bind(CSS);
                CSS.supports = (...args) => args.join(' ').includes('timeline') ? false : supports(...args);""")
        page = context.new_page()
        page.goto(origin, wait_until="networkidle")
        stage = page.locator(".fm-scene > section").nth(1)
        stage.scroll_into_view_if_needed()
        state = stage.evaluate(_STATE)
        state["control_hidden"] = not page.locator("[data-scene-toggle]").is_visible()
        state["passed"] = not state["ready"] and state["animation"] == "none" and state["opacity"] == 1 and state["control_hidden"]
        return state
    finally:
        context.close()


def review_scenes(dist: Path, output: Path) -> dict:
    from playwright.sync_api import sync_playwright

    output.mkdir(parents=True, exist_ok=True)
    with local_server(dist) as origin, sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            active = [_active_review(browser, origin, output, width) for width in (390, 1280)]
            no_js = _fallback_review(browser, origin, no_js=True)
            unsupported = _fallback_review(browser, origin, no_js=False)
        finally:
            browser.close()
    report = {"active": active, "no_javascript": no_js, "unsupported_gate": unsupported,
              "passed": all(all(case["checks"].values()) for case in active) and no_js["passed"] and unsupported["passed"]}
    (output / "scene-checks.json").write_text(json.dumps(report, indent=2))
    if not report["passed"]:
        raise ValueError(f"Scroll scene checks failed; see {output / 'scene-checks.json'}")
    return report
