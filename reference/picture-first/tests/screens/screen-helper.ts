import { chromium, type Page } from "playwright";
import { TESTED_SIZES } from "../../src/screens/screens.ts";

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
    browser = await chromium.launch();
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
          context = await browser.newContext({
            viewport: { width: size.width, height: size.height },
            reducedMotion: motion,
          });
          const page = await context.newPage();
          await page.goto(pageUrl);
          await check(page, { size, motion });
        } catch (cause) {
          caseFailed = true;
          throw new Error(`${label}: ${String(cause)}`, { cause });
        } finally {
          // Closing a context closes all its pages. Preserve the original case failure.
          try { await context?.close(); } catch (cause) {
            if (!caseFailed) throw new Error(`${label}: cleanup failed: ${String(cause)}`, { cause });
          }
        }
      }
    }
  } catch (error) {
    failed = true;
    throw error;
  } finally {
    try { await browser.close(); } catch (error) {
      if (!failed) throw error;
    }
  }
}
