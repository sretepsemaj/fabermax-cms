import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { chromium } from 'playwright';
import { bounded } from '../screens/screen-helper.ts';
import { pictureFirst as skin } from '../../../../src/designs/picture-first/skin/index.ts';
import { PICTURE_FIRST_CURVE } from '../../../../src/designs/picture-first/motion/curve.ts';
import { screensCss } from '../../../../src/designs/picture-first/screens/screens.ts';
import { resolveScreenMedia } from '../../../../src/designs/picture-first/screens/resolve-screen-media.ts';
import { checkStylesheets } from '../../../../src/designs/picture-first/screens/stylesheet-check.ts';

test('DES-TPL-1, DES-TPL-1: package assets, reference tokens and system-selected CSS', async () => {
  assert.equal(skin.curve, PICTURE_FIRST_CURVE);
  assert.deepEqual(skin.symbols, []);
  assert.deepEqual(Object.keys(skin.styles), ['base', 'Home', 'Media', 'Content', 'Piece']);
  assert.equal(new Set(Object.values(skin.styles).map(String)).size, 5);
  const css = skin.styles;
  for (const palette of Object.values(skin.tokens.colors)) for (const [key, value] of Object.entries(palette)) {
    assert.ok(css.base.includes(`--${key}: ${value}`));
  }
  assert.deepEqual(skin.tokens.fonts, { display: '"Iowan Old Style", Georgia, serif', ui: '"Avenir Next", "Segoe UI", system-ui, sans-serif' });
  assert.match(css.Home, /height: 100svh; overflow: hidden/);
  assert.match(css.Media, /height: 250svh/);
  assert.match(css.Content, /min-height: 125svh/); // DES-CNT-1 content-only shorter tracks
  assert.doesNotMatch(css.Content, /210svh/);
  assert.match(css.Content, /nth-of-type\(even\)/);
  assert.match(css.base, /position: sticky/);
  assert.match(css.base, /object-fit: contain/);
  assert.doesNotMatch(Object.values(css).join(''), /data-theme|@import|@font-face|url\(|Cormorant|Jost/);
  assert.deepEqual(await checkStylesheets(), []);
  const browser = await chromium.launch({ timeout: 10000 });
  try {
    const page = await bounded(browser.newPage(), 'skin styles page');
    await page.route('**/*', () => { throw new Error('Unexpected network request'); });
    await page.setContent(`<style>${resolveScreenMedia(screensCss() + css.base + css.Home)}</style><body class="g-body"><div class="h-page"><div class="g-stage"><div class="g-photo"></div><div class="g-words"></div></div></div>`);
    // DES-HDR-1: the site stays light even when the device asks for dark.
    for (const mode of ['light', 'dark'] as const) {
      await page.emulateMedia({ colorScheme: mode });
      const values = await page.evaluate(() => Object.fromEntries(['wall','ink','muted','line','chip','frame'].map(k => [k, getComputedStyle(document.documentElement).getPropertyValue('--'+k).trim()])));
      assert.deepEqual(values, skin.tokens.colors.light, mode);
    }
    await page.emulateMedia({ reducedMotion: 'reduce' });
    assert.deepEqual(await page.locator('.g-photo').evaluate(e => [getComputedStyle(e).opacity, getComputedStyle(e).transform]), ['1', 'none']);
  } finally { await bounded(browser.close(), 'skin cleanup'); }
});

test('DES-TPL-1: all fragments escape text once, preserve links and active navigation', async () => {
  const text = `<b>&amp; " '</b>`;
  const site = { name: text, tagline: text, nav: [{ label: text, path: `/x?${text}` }, { label: text, path: '/other' }] };
  const browser = await chromium.launch({ timeout: 10000 });
  try {
    const page = await bounded(browser.newPage(), 'skin fragments page');
    for (const [key, html] of Object.entries({ sharedHeader: skin.sharedHeader(site, site.nav[0].path), sharedFooter: skin.sharedFooter(site), homeHeader: skin.homeHeader(site), homeFooter: skin.homeFooter(site) })) {
      assert.doesNotMatch(html, /<b>/);
      assert.match(html, /&amp;amp;/);
      assert.match(html, /&quot;/);
      assert.match(html, /&#39;/);
      await page.setContent(html);
      if (key !== 'homeFooter') assert.equal(await page.locator('.s-name').textContent(), text);
      if (key === 'homeHeader' || key === 'sharedFooter') assert.equal(await page.locator('p').textContent(), text);
      if (key !== 'homeHeader') {
        const nav = await page.locator('nav a').evaluateAll(es => es.map(e => ({ label: e.textContent, path: e.getAttribute('href') })));
        assert.deepEqual(nav.slice(0, 2), site.nav);
        assert.equal(await page.locator('nav').getAttribute('aria-label'), 'Pages');
      }
      if (key === 'sharedHeader') {
        assert.equal(await page.locator('.wide.on').getAttribute('href'), site.nav[0].path);
        // DES-HDR-1: the phone Menu marks the same page.
        assert.equal(await page.locator('.s-menu .on').getAttribute('href'), site.nav[0].path);
      }
    }
    assert.doesNotMatch(skin.sharedHeader(site), /wide on/);
    assert.equal(skin.sharedHeader(site, '<unsafe>'), skin.sharedHeader(site));
  } finally { await bounded(browser.close(), 'skin cleanup'); }
});
