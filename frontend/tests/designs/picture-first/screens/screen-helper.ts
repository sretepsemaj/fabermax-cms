import * as pw from "playwright";
import type { Page } from "playwright";
import { TESTED_SIZES } from "../../../../src/designs/picture-first/screens/screens.ts";

export async function bounded<T>(promise: Promise<T>, label = 'browser operation', ms = 10000): Promise<T> {
  let timer: ReturnType<typeof setTimeout> | undefined;
  try {
    return await Promise.race([promise, new Promise<never>((_, reject) => {
      timer = setTimeout(() => reject(new Error(`${label}: timeout`)), ms);
    })]);
  } finally { clearTimeout(timer); }
}

export interface ScreenCase {
  size: (typeof TESTED_SIZES)[number];
  motion: "no-preference" | "reduce";
}

/** Visit caller HTML in isolated Chromium contexts at every tested size and motion. */
export async function forEachScreen(
  pageUrl: string,
  check: (page: Page, screen: ScreenCase) => void | Promise<void>,
): Promise<void> {
  let browser;
  try {
    browser = await (pw.chromium ?? (pw as {default?: typeof pw}).default?.chromium).launch({ timeout: 10000 });
  } catch (cause) {
    throw new Error(`Chromium browser is missing: ${String(cause)}`, { cause });
  }
  let failed = false;
  try {
    for (const size of TESTED_SIZES) {
      for (const motion of ["no-preference", "reduce"] as const) {
        let context;
        let caseFailed = false;
        const label = `${size.name} (${size.width} × ${size.height}), ${motion}`;
        try {
          context = await bounded(browser.newContext({
            viewport: { width: size.width, height: size.height },
            reducedMotion: motion,
          }), 'screen context');
          context.setDefaultTimeout(5000);
          context.setDefaultNavigationTimeout(5000);
          const page = await bounded(context.newPage(), 'screen page');
          await page.goto(pageUrl, { timeout: 5000 });
          await check(page, { size, motion });
        } catch (cause) {
          caseFailed = true;
          throw new Error(`${label}: ${String(cause)}`, { cause });
        } finally {
          // Closing a context closes all its pages. Preserve the original case failure.
          try { await bounded(Promise.resolve(context?.close()), 'context cleanup'); } catch (cause) {
            if (!caseFailed) throw new Error(`${label}: cleanup failed: ${String(cause)}`, { cause });
          }
        }
      }
    }
  } catch (error) {
    failed = true;
    throw error;
  } finally {
    try { await bounded(browser.close(), 'browser cleanup'); } catch (error) {
      if (!failed) throw error;
    }
  }
}
