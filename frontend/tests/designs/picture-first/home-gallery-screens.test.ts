import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { basename } from 'node:path';
import { forEachScreen, bounded } from './screens/screen-helper.ts';
import { fixture, own, html, emptyGallery, emptyPath, emptyTitle, emptyIntro, children } from './home-gallery-fixture.ts';

declare global { interface Window { __ownStep: (time: number) => void } }
function state() {
  const alpha = (e: Element) => { let a = 1; for (let n: Element | null = e; n; n = n.parentElement) { const s = getComputedStyle(n); if (s.display === 'none' || s.visibility === 'hidden') return 0; a *= Number(s.opacity); } return a; };
  const inside = (e: Element) => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && r.top >= -1 && r.bottom <= innerHeight + 1 && r.left >= -1 && r.right <= innerWidth + 1; };
  const stage = document.querySelector('.h-stage')!;
  const visible = (e: Element) => alpha(e) > .5 && e.getBoundingClientRect().height > 0;
  return { overflow: document.documentElement.scrollWidth > innerWidth + 1 || Math.abs(document.querySelector('.h-page')!.getBoundingClientRect().height - innerHeight) > 1,
    images: [...stage.querySelectorAll('img')].map(i => ({ alt: i.alt, width: i.width, height: i.height, attrWidth: i.getAttribute('width'), attrHeight: i.getAttribute('height'), loaded: i.complete && i.naturalWidth > 0, alpha: alpha(i), inside: inside(i) })),
    headings: [...stage.querySelectorAll('h2')].filter(visible).map(e => e.textContent), labels: [...stage.querySelectorAll('.g-eyebrow')].filter(visible).map(e => e.textContent),
    empty: [...stage.querySelectorAll('h2,.g-eyebrow')].some(e => visible(e) && !e.textContent?.trim()),
    blankDetails: [...stage.querySelectorAll('.h-details')].some(e => !e.textContent?.trim() && e.getBoundingClientRect().height > 0),
    link: [...stage.querySelectorAll('.g-ask a')].some(a => visible(a) && inside(a) && a.getAttribute('href') === '/pastels') };
}

test('DES-HOM-1 DES-GAL-1 DES-SCR-1 DES-MOT-1: own pictures and empty galleries at ten screen/motion cases', { timeout: 180000 }, async () => {
  const { data, rows } = own(), galleries = emptyGallery(), all = structuredClone(galleries);
  all.media = all.media.filter((m: any) => m.collection !== 'pastels');
  const hidden = structuredClone(galleries); hidden.pages.find((p: any) => p.path === emptyPath).content.show_page_header = false;
  const imageUrl = (p: string) => '/images/' + basename(p), origin = 'http://fixture.test';
  const docs = new Map([['/own', await html(data, '/', { imageUrl })], ['/empty', await html(galleries, emptyPath, { imageUrl })], ['/empty-off', await html(hidden, emptyPath, { imageUrl })], ['/index', await html(galleries, '/pastels', { imageUrl })], ['/all', await html(all, '/pastels', { imageUrl })]]);
  const assets = new Map<string, Buffer>(fixture.media.filter((m: any) => m.media_type === 'image').map((m: any) => ['/images/' + basename(m.file_path), readFileSync(new URL('../fixtures/mary/' + basename(m.file_path), import.meta.url))]));
  const cases = new Set<string>();
  await forEachScreen('about:blank', async (page, { size, motion }) => {
    cases.add(`${size.width}x${size.height}:${motion}`); const errors: string[] = [];
    page.on('pageerror', e => errors.push(e.message));
    const route = (r: import('playwright').Route) => { const u = new URL(r.request().url()); if (u.origin !== origin) { errors.push('External request'); return r.abort(); } if (docs.has(u.pathname)) return r.fulfill({ contentType: 'text/html', body: docs.get(u.pathname) }); if (assets.has(u.pathname)) return r.fulfill({ contentType: 'image/webp', body: assets.get(u.pathname) }); return r.fulfill({ status: 404, body: '' }); };
    await bounded(page.route('**/*', route), 'local routing');
    await bounded(page.addInitScript(() => { let time = 4000, id = 0; const jobs = new Map<number, FrameRequestCallback>(); Date.now = () => time; window.requestAnimationFrame = fn => { jobs.set(++id, fn); return id; }; window.cancelAnimationFrame = n => { jobs.delete(n); }; window.__ownStep = t => { time = t; const work = [...jobs.values()]; jobs.clear(); for (const fn of work) fn(t); }; }), 'clock install');
    await page.goto(origin + '/own', { waitUntil: 'load', timeout: 10000 });
    await page.waitForFunction(() => [...document.querySelectorAll<HTMLImageElement>('.h-stage img')].every(i => i.complete && i.naturalWidth > 0), null, { timeout: 10000 });
    const check = async (i: number) => {
      const s = await bounded(page.evaluate(state), 'own slide'); assert.ok(!s.overflow && !s.empty && !s.blankDetails); assert.ok(s.link);
      const image = s.images.find(v => v.alt === rows[i].photo.alt && v.alpha >= .999 && v.loaded && v.inside); assert.ok(image, `slide ${i} ${size.name}`);
      const media = data.media.find((m: any) => m.file_path === rows[i].photo.path); assert.equal(Number(image.attrWidth), media.width); assert.equal(Number(image.attrHeight), media.height);
      assert.deepEqual(s.headings, rows[i].title ? [rows[i].title] : []); assert.deepEqual(s.labels, rows[i].label ? [rows[i].label] : []);
    };
    if (motion === 'reduce') {
      for (let i = 0; i < rows.length; i++) { if (i) await page.getByRole('button', { name: 'Next picture' }).click({ timeout: 5000 }); await check(i); }
      await bounded(page.evaluate(() => window.__ownStep(999999)), 'no automatic reduced motion'); await check(7);
    } else {
      let cross = false; const seen = new Set<string>();
      for (let t = 0; t <= rows.length * 8000; t += 200) {
        await bounded(page.evaluate(t => window.__ownStep(t), t), 'clock step'); const s = await bounded(page.evaluate(state), 'handover');
        assert.ok(!s.overflow && !s.empty && !s.blankDetails); assert.ok(s.images.some(i => i.loaded && i.inside && i.alpha >= .5), `blank at ${t}`);
        if (s.images.filter(i => i.inside && i.alpha > .02).length > 1) cross = true;
        for (const i of s.images) if (i.inside && i.alpha >= .999) seen.add(i.alt);
        if (t % 8000 === 4000) await check(Math.floor(t / 8000) % rows.length);
      }
      assert.ok(cross); for (const row of rows) assert.ok(seen.has(row.photo.alt));
    }
    for (const path of ['/empty', '/empty-off', '/index', '/all']) {
      await page.goto(origin + path, { waitUntil: 'load', timeout: 10000 });
      await bounded(page.evaluate(() => window.__ownStep(4000)), 'gallery frame');
      assert.ok(await bounded(page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1), 'gallery overflow'));
      if (path.startsWith('/empty')) {
        assert.equal(await page.locator('h1').textContent({ timeout: 5000 }), emptyTitle);
        if (path === '/empty-off') {
          const heading = await bounded(page.locator('h1').evaluate(e => ({ hidden: e.classList.contains('s-hidden'), height: e.getBoundingClientRect().height, display: getComputedStyle(e).display })), 'hidden empty heading');
          assert.ok(heading.hidden && heading.height <= 1); assert.notEqual(heading.display, 'none');
        }
        assert.ok((await page.locator('.s-title').textContent({ timeout: 5000 }))?.includes(emptyIntro));
        const geometry = await bounded(page.evaluate(() => ({ images: document.querySelectorAll('main img').length, main: document.querySelector('main')!.getBoundingClientRect().height, gap: document.querySelector('.s-foot')!.getBoundingClientRect().top - document.querySelector('.s-title')!.getBoundingClientRect().bottom })), 'empty geometry');
        assert.equal(geometry.images, 0); assert.ok(geometry.main <= 64 && geometry.gap <= 96);
      } else {
        const expected = children(path === '/all' ? all : galleries);
        assert.deepEqual(await bounded(page.locator('main a').evaluateAll(xs => xs.map(a => a.getAttribute('href'))), 'order'), expected.map((p: any) => p.path));
        for (const child of expected) {
          if (path !== '/all' && child.path !== emptyPath) continue;
          const link = page.locator(`main a[href="${child.path}"]`); await bounded(link.evaluate(e => e.scrollIntoView({ block: 'center' })), 'cover scroll');
          await bounded(page.evaluate(() => window.__ownStep(4000)), 'index names frame');
          const name = await bounded(link.evaluate(e => { const span = e.querySelector('span')!; return { height: e.getBoundingClientRect().height, opacity: getComputedStyle(span).opacity, display: getComputedStyle(span).display, text: span.textContent, images: e.querySelectorAll('img').length }; }), 'name-only geometry');
          assert.ok(name.height >= 44); assert.equal(name.opacity, '1'); assert.notEqual(name.display, 'none'); assert.equal(name.images, 0); assert.equal(name.text, child.nav_label || child.title);
        }
      }
    }
    if (motion === 'no-preference') {
      const context = await bounded(page.context().browser()!.newContext({ javaScriptEnabled: false, viewport: { width: size.width, height: size.height } }), 'no-script context');
      try { await bounded(context.route('**/*', route), 'no-script routing'); const p = await bounded(context.newPage(), 'no-script page'); await p.goto(origin + '/own', { waitUntil: 'load', timeout: 10000 }); const s = await bounded(p.evaluate(state), 'first frame'); assert.ok(!s.overflow && s.link && !s.blankDetails); assert.ok(s.images.some(i => i.alt === rows[0].photo.alt && i.inside && i.loaded && i.alpha === 1)); } finally { await bounded(context.close(), 'no-script cleanup'); }
    }
    assert.deepEqual(errors, []);
  });
  assert.equal(cases.size, 10);
});
