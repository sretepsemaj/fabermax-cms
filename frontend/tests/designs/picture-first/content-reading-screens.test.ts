import test from 'node:test';
import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { readFileSync } from 'node:fs';
import { basename } from 'node:path';
import type { Page } from 'playwright';
import { renderSitePage } from '../../../src/designs/picture-first/site.ts';
import { readingFixture } from './content-reading-fixture.ts';
import { interleavedFixture, orderWords, assertWordOrder } from './picture-order-fixture.ts';
import { bounded, forEachScreen } from './screens/screen-helper.ts';

function state() {
  const alpha = (e: Element) => { let a = 1; for (let n: Element | null = e; n; n = n.parentElement) { const s = getComputedStyle(n); if (s.display === 'none' || s.visibility === 'hidden' || s.visibility === 'collapse') return 0; a *= Number(s.opacity); } return a; };
  const intersects = (r: DOMRect) => r.width > 0 && r.height > 0 && r.bottom > 0 && r.top < innerHeight && r.right > 0 && r.left < innerWidth;
  const inside = (r: DOMRect) => r.width > 0 && r.height > 0 && r.top >= -1 && r.bottom <= innerHeight + 1 && r.left >= -1 && r.right <= innerWidth + 1;
  const main = document.querySelector('main')!;
  let visible = [...main.querySelectorAll('img')].some(e => e.complete && e.naturalWidth > 0 && alpha(e) >= .5 && intersects(e.getBoundingClientRect()));
  const walker = document.createTreeWalker(main, NodeFilter.SHOW_TEXT);
  for (let t = walker.nextNode(); t && !visible; t = walker.nextNode()) {
    if (!t.textContent?.trim() || !t.parentElement || t.parentElement.closest('script,style,header,footer') || alpha(t.parentElement) < .5) continue;
    const range = document.createRange(); range.selectNodeContents(t); visible = [...range.getClientRects()].some(intersects);
  }
  return { visible, y: scrollY, photos: [...main.querySelectorAll('img')].map(alpha), overflow: document.documentElement.scrollWidth > innerWidth + 1, tracks: [...main.querySelectorAll('.c-track')].map(e => {
    const img = e.querySelector('img')!, words = e.querySelector('.g-words')!;
    return { height: e.getBoundingClientRect().height, fit: inside(img.getBoundingClientRect()) && inside(words.getBoundingClientRect()) && alpha(img) >= .5 && alpha(words) >= .5, pic: alpha(img), words: alpha(words) };
  }) };
}
async function scroll(page: Page, y: number) {
  await bounded(page.evaluate(y => { scrollTo(0, y); return new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(() => requestAnimationFrame(resolve)))); }, y), 'scroll frames', 5000);
}
async function typography(page: Page) {
  const values = await bounded(page.evaluate(() => {
    const size = (e: Element) => parseFloat(getComputedStyle(e).fontSize);
    return {
      headings: [...document.querySelectorAll('.c-text-section h2, .c-text-section dt')].map(e => ({ font: getComputedStyle(e).fontFamily, size: size(e), body: size(e.closest('.c-text-section')!), gap: parseFloat(getComputedStyle(e).marginTop) })),
      display: getComputedStyle(document.documentElement).getPropertyValue('--display').trim(),
      text: [...document.querySelectorAll('.c-text-body, .c-answer, .c-body')].map(e => e.getBoundingClientRect().width),
      rem: size(document.documentElement),
      // Space between one CV entry and the next: the blank line between them must not show as an extra line.
      gaps: [...document.querySelectorAll('.c-answer')].flatMap(a => { const ps = [...a.querySelectorAll(':scope > p')].map(p => p.getBoundingClientRect()); return ps.slice(1).map((r, i) => ({ gap: r.top - ps[i].bottom, body: size(a) })); }),
      years: [...document.querySelectorAll('.c-year')].map(e => ({ left: e.getBoundingClientRect().left, width: e.getBoundingClientRect().width })),
      links: [...document.querySelectorAll('.c-text-section li a, .c-contact-details > a')].map(e => ({ height: e.getBoundingClientRect().height, decoration: getComputedStyle(e).textDecorationLine, list: e.closest('ul') ? getComputedStyle(e.closest('ul')!).listStyleType : 'none' })),
    };
  }), 'typography');
  for (const h of values.headings) { assert.ok(h.size >= h.body * 1.3); assert.equal(h.font, values.display); assert.ok(h.gap >= h.body); }
  for (const width of values.text) assert.ok(width <= 40 * values.rem + 1);
  for (const g of values.gaps) assert.ok(g.gap >= 0 && g.gap <= g.body, `DES-CNT-2 CV entries ${g.gap}px apart`);
  for (const year of values.years) { assert.ok(Math.abs(year.left - values.years[0].left) <= 1); assert.ok(Math.abs(year.width - values.years[0].width) <= 1); }
  for (const l of values.links) { assert.ok(l.height >= 44); assert.equal(l.list, 'none'); assert.ok(l.decoration.includes('underline')); }
}
async function shortHeader(page: Page) {
  const h = await bounded(page.evaluate(() => {
    const header = document.querySelector('header')!;
    return { height: header.getBoundingClientRect().height, logo: header.querySelector('img')?.getBoundingClientRect().height, title: parseFloat(getComputedStyle(document.querySelector('.s-title h1')!).fontSize), body: parseFloat(getComputedStyle(document.body).fontSize), links: [...header.querySelectorAll('.s-nav > a')].map(a => ({ font: parseFloat(getComputedStyle(a).fontSize), height: a.getBoundingClientRect().height })) };
  }), 'short header');
  assert.ok(h.height <= 70.2, `header ${h.height}`); assert.ok(h.body >= 15); assert.ok(h.links.length);
  for (const a of h.links) { assert.ok(a.font >= 13); assert.ok(a.height >= 44); }
  if (h.logo !== undefined) assert.ok(h.title <= h.logo);
}

test('DES-CNT-1 DES-CNT-2 DES-SID-1 DES-HDR-1: split content at five screens, both motion settings and without JavaScript', { timeout: 220000 }, async () => {
  const { data } = readingFixture(), documents = new Map<string, string>();
  const contact = data.pages.find((p: any) => p.path === '/contact');
  const at = contact.content.sections.findIndex((s: any) => s.layout === 'slot_section.contact_visit');
  const [visit] = contact.content.sections.splice(at, 1);
  contact.content.sections.push(visit); // Mary's actual edit: text before contact.
  visit.content.values.name = 'Mary browser contact';
  visit.content.values.socials = [{ link: { label: 'Social profile', href: 'https://example.test/profile' } }];
  visit.content.values.action = { label: 'Book a visit', href: '/about' };
  const paths = ['/about', '/contact', '/about/selected-press'];
  for (const path of paths) {
    const result = await bounded(renderSitePage({ ...data, path, imageUrl: (p: string) => '/images/' + basename(p) }), 'render');
    assert.equal(result.kind, 'page'); if (result.kind !== 'page') throw Error('Not rendered'); documents.set(path, result.html);
  }
  const titleOff = structuredClone(data);
  titleOff.pages.find((p: any) => p.path === '/contact').content.show_page_header = false;
  const hidden = await bounded(renderSitePage({ ...titleOff, path: '/contact', imageUrl: (p: string) => '/images/' + basename(p) }), 'title-off render');
  assert.equal(hidden.kind, 'page');
  if (hidden.kind === 'page') documents.set('/contact-title-off', hidden.html);
  paths.push('/contact-title-off');
  for (const template of ['content', 'contact']) {
    const ordered = interleavedFixture(template);
    const result = await bounded(renderSitePage({ ...ordered.data, path: ordered.page.path, imageUrl: (p: string) => '/images/' + basename(p) }), 'interleaved render');
    assert.equal(result.kind, 'page');
    if (result.kind === 'page') { assertWordOrder(result.html); documents.set('/ordered-' + template, result.html); paths.push('/ordered-' + template); }
  }
  const logo = structuredClone(data); logo.site.identity.logo_path = data.media.find((i: any) => i.media_type === 'image').file_path;
  const logoResult = await bounded(renderSitePage({ ...logo, path: '/about', imageUrl: (p: string) => '/images/' + basename(p) }), 'logo render');
  assert.equal(logoResult.kind, 'page'); if (logoResult.kind === 'page') documents.set('/logo-about', logoResult.html);
  const assets = new Map<string, Buffer>(data.media.filter((i: any) => i.media_type === 'image').map((i: any) => ['/images/' + basename(i.file_path), readFileSync(new URL('../fixtures/mary/' + basename(i.file_path), import.meta.url))]));
  const server = createServer((req, res) => {
    const path = new URL(req.url!, 'http://127.0.0.1').pathname;
    if (documents.has(path)) { res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8' }); res.end(documents.get(path)); }
    else if (assets.has(path)) { res.writeHead(200, { 'Content-Type': 'image/webp' }); res.end(assets.get(path)); }
    else { res.writeHead(404); res.end(); }
  });
  server.requestTimeout = 5000; server.headersTimeout = 5000;
  try {
    await bounded(new Promise<void>((resolve, reject) => { server.once('error', reject); server.listen(0, '127.0.0.1', resolve); }), 'server startup');
    const origin = 'http://127.0.0.1:' + (server.address() as { port: number }).port;
    const load = async (p: Page, path: string) => { await p.goto(origin + path, { waitUntil: 'load', timeout: 5000 }); await p.waitForFunction(() => [...document.images].every(i => i.complete && i.naturalWidth > 0), null, { timeout: 5000 }); };
    const cases = new Set<string>();
    await forEachScreen('about:blank', async (page, { size, motion }) => {
      cases.add(`${size.name}:${motion}`);
      const errors: string[] = []; page.on('pageerror', e => errors.push(e.message));
      await bounded(page.route('**/*', route => { if (new URL(route.request().url()).origin === origin) return route.continue(); errors.push('External request'); return route.abort(); }), 'local-only routing');
      for (const path of paths) {
        await load(page, path); await typography(page);
        if (size.height === 390) await shortHeader(page);
        if (path.startsWith('/ordered-')) {
          const blocks = await bounded(page.evaluate(words => words.map(word => {
            const el = [...document.querySelectorAll('main .c-body, main .c-text-body')].find(e => e.textContent === word)!;
            const r = el.getBoundingClientRect(); return { top: r.top, bottom: r.bottom, width: r.width, height: r.height };
          }), orderWords), 'interleaved geometry');
          for (const [i, block] of blocks.entries()) { assert.ok(block.width > 0 && block.height > 0); if (i) assert.ok(block.top >= blocks[i - 1].bottom - 1, 'ordered blocks never overlap'); }
        }
        if (path === '/contact-title-off') {
          const h1 = page.getByRole('heading', { level: 1, name: 'Contact', exact: true });
          assert.equal(await bounded(h1.count(), 'accessible title count'), 1);
          const title = await bounded(h1.evaluate(e => {
            const s = getComputedStyle(e), r = e.getBoundingClientRect();
            let accessible = true;
            for (let p: Element | null = e; p; p = p.parentElement) {
              const style = getComputedStyle(p);
              if (p.hasAttribute('hidden') || p.getAttribute('aria-hidden') === 'true' || style.display === 'none' || style.visibility === 'hidden') accessible = false;
            }
            return { accessible, first: document.querySelector('h1') === e, hidden: e.classList.contains('s-hidden'), width: r.width, height: r.height, clip: s.clip, clipPath: s.clipPath, position: s.position,
              band: e.parentElement!.getBoundingClientRect().height,
              gap: document.querySelector('main')!.getBoundingClientRect().top - document.querySelector('header')!.getBoundingClientRect().bottom };
          }), 'title-off geometry');
          assert.ok(title.accessible && title.first && title.hidden);
          assert.ok(title.width <= 1 && title.height <= 1);
          assert.ok(title.clip !== 'auto' || title.clipPath !== 'none');
          assert.equal(title.position, 'absolute');
          assert.ok(title.band <= 1 && Math.abs(title.gap) <= 1, 'no empty title band');
        }
        if (path === '/contact' || path === '/contact-title-off') {
          const photo = await bounded(page.locator('.c-contact-photo').boundingBox(), 'contact photo box');
          const details = await bounded(page.locator('.c-contact-details').boundingBox(), 'contact details box');
          assert.ok(photo && details);
          if (size.width === 390) assert.ok(photo.y + photo.height <= details.y + 1);
          if (size.width >= 1180) assert.ok(photo.x + photo.width <= details.x + 1);
          assert.equal(await bounded(page.locator('main a[href^="mailto:"]').count(), 'email link count'), 1);
          assert.equal(await bounded(page.locator('main a[href^="tel:"]').count(), 'phone link count'), 1);
          assert.equal(await bounded(page.getByRole('link', { name: 'Social profile', exact: true }).count(), 'social link count'), 1);
          assert.equal(await bounded(page.getByRole('link', { name: 'Book a visit', exact: true }).count(), 'visit link count'), 1);
        }
        const max = await bounded(page.evaluate(() => Math.max(0, document.documentElement.scrollHeight - innerHeight)), 'scroll extent');
        const step = Math.floor(size.height * .1); assert.ok(max / step < 2500);
        const fit: boolean[] = [];
        for (let y = 0;; y = Math.min(max, y + step)) {
          await scroll(page, y); const s = await bounded(page.evaluate(state), 'content state');
          assert.ok(!s.overflow, path + ' overflow');
          for (const opacity of s.photos) assert.equal(opacity, 1, path + ' photo must stay fully opaque');
          if (path !== '/about/selected-press') assert.ok(s.visible, `${path} ${size.name} ${motion} empty at ${s.y}`);
          for (const [i, track] of s.tracks.entries()) { assert.ok(track.height <= size.height * 1.5 + 1, `${path} track ${i}: ${track.height}`); assert.ok(track.pic >= .5 && track.words >= .5); fit[i] ||= track.fit; }
          if (y === max) break;
        }
        if (size.height === 390) assert.ok(fit.every(Boolean), path + ' scenes must fit picture and words together');
      }
      if (size.height === 390) { await load(page, '/logo-about'); await shortHeader(page); }
      assert.deepEqual(errors, []);
      if (motion === 'no-preference') {
        const context = await bounded(page.context().browser()!.newContext({ javaScriptEnabled: false, viewport: { width: size.width, height: size.height } }), 'no-script context');
        try {
          context.setDefaultTimeout(5000); context.setDefaultNavigationTimeout(5000);
          await bounded(context.route('**/*', r => new URL(r.request().url()).origin === origin ? r.continue() : r.abort()), 'no-script local routing');
          const p = await bounded(context.newPage(), 'no-script page');
          for (const path of paths) {
            await load(p, path);
            const count = await bounded(p.locator('main img, main .g-words, main .c-text-section').count(), 'no-script count'); assert.ok(count > 0);
            for (let i = 0; i < count; i++) {
              const e = p.locator('main img, main .g-words, main .c-text-section').nth(i);
              await e.scrollIntoViewIfNeeded({ timeout: 5000 });
              const visible = await bounded(e.evaluate(e => {
                let opacity = 1; for (let n: Element | null = e; n; n = n.parentElement) { const s = getComputedStyle(n); if (s.display === 'none' || s.visibility === 'hidden') return false; opacity *= Number(s.opacity); }
                const r = e.getBoundingClientRect(); return opacity >= .5 && r.width > 0 && r.height > 0 && r.top < innerHeight && r.bottom > 0;
              }), 'no-script reachable'); assert.ok(visible);
            }
            assert.ok(!(await bounded(p.evaluate(state), 'no-script overflow')).overflow);
          }
        } finally { await bounded(context.close(), 'no-script cleanup'); }
      }
    });
    assert.equal(cases.size, 10);
  } finally { server.closeAllConnections(); if (server.listening) await bounded(new Promise<void>((resolve, reject) => server.close(e => e ? reject(e) : resolve())), 'server shutdown'); }
});
