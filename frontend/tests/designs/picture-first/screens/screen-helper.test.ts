import assert from "node:assert/strict";
import { test } from "node:test";
import { chromium, type Page } from "playwright";
import { TESTED_SIZES } from "../../../../src/designs/picture-first/screens/screens.ts";
import { forEachScreen } from "./screen-helper.ts";

const fixture = new URL("./fixture.html", import.meta.url).href;
function closed(pages: Page[]) {
  for (const page of pages) {
    assert.ok(page.isClosed());
    assert.equal(page.context().browser()?.isConnected(), false);
  }
}

test("DES-SCR-1: real fixture spans all ten isolated viewports without sideways scroll", async () => {
  const pages: Page[] = [];
  const seen: string[] = [];
  await forEachScreen(fixture, async (page, { size, motion }) => {
    pages.push(page);
    assert.ok(TESTED_SIZES.includes(size));
    assert.deepEqual(page.viewportSize(), { width: size.width, height: size.height });
    const actual = await page.evaluate(() => ({
      width: innerWidth, height: innerHeight,
      body: document.body.getBoundingClientRect().width,
      content: document.querySelector("main")!.getBoundingClientRect().width,
      scroll: Math.max(document.body.scrollWidth, document.documentElement.scrollWidth),
      reduced: matchMedia("(prefers-reduced-motion: reduce)").matches,
      normal: matchMedia("(prefers-reduced-motion: no-preference)").matches,
      fresh: !(window as any).visited,
    }));
    assert.equal(actual.width, size.width);
    assert.equal(actual.height, size.height);
    assert.equal(actual.body, size.width);
    assert.equal(actual.content, size.width);
    assert.equal(actual.scroll, size.width);
    assert.equal(actual.reduced, motion === "reduce");
    assert.equal(actual.normal, motion === "no-preference");
    assert.ok(actual.fresh);
    await page.evaluate(() => { (window as any).visited = true; });
    seen.push(`${size.name}/${motion}`);
  });
  assert.deepEqual(seen, TESTED_SIZES.flatMap(size => ["no-preference", "reduce"].map(m => `${size.name}/${m}`)));
  assert.equal(new Set(pages).size, 10);
  closed(pages);
});

for (const asynchronous of [false, true]) {
  test(`DES-SCR-1: labels and preserves ${asynchronous ? "async" : "sync"} caller failure and cleans up`, async () => {
    const pages: Page[] = [];
    const original = new Error("caller sentinel");
    await assert.rejects(forEachScreen("data:text/html,<title>Independent</title>", (page, { size, motion }) => {
      pages.push(page);
      if (size.name === "laptop" && motion === "reduce") {
        if (asynchronous) return Promise.reject(original);
        throw original;
      }
    }), (error: Error) => {
      assert.match(error.message, /laptop.*1440.*900.*reduce/);
      assert.equal(error.cause, original);
      assert.doesNotMatch(error.message, /browser is missing/);
      return true;
    });
    closed(pages);
  });
}

test("DES-SCR-1: navigation failure is labeled, not a missing browser", async () => {
  await assert.rejects(forEachScreen(new URL("./nonexistent-scr-test-1.html", import.meta.url).href, () => {
    assert.fail("must not check failed navigation");
  }), (error: Error) => {
    assert.match(error.message, new RegExp('phone.*390.*844.*no-preference'));
    assert.match(String(error.cause), /ERR_FILE_NOT_FOUND/);
    assert.doesNotMatch(error.message, /browser is missing/);
    return true;
  });
});

test("DES-SCR-1: absent Chromium rejects without skipping or checking", async () => {
  const launch = chromium.launch;
  const original = new Error("missing executable sentinel");
  try {
    chromium.launch = async () => { throw original; };
    await assert.rejects(forEachScreen(fixture, () => assert.fail("must not check")), (error: Error) => {
      assert.match(error.message, /Chromium browser is missing/);
      assert.equal(error.cause, original);
      return true;
    });
  } finally {
    chromium.launch = launch;
  }
});
