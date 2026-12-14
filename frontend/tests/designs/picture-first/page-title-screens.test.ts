import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { basename } from 'node:path';
import { renderSitePage } from '../../../src/designs/picture-first/site.ts';
import { bounded, forEachScreen } from './screens/screen-helper.ts';

const fixture = JSON.parse(readFileSync(new URL('../fixtures/mary/cms-live.json', import.meta.url), 'utf8'));
test('DES-TTL-1 DES-SCR-1: both galleries have accessible clipped titles and no title band on ten screens', { timeout: 60000 }, async () => {
  const data = structuredClone(fixture);
  const galleries = data.pages.filter((p: any) => p.published && p.template === 'media');
  const index = galleries.find((p: any) => galleries.some((c: any) => c.nav_parent_id === p.id));
  const category = galleries.find((p: any) => !galleries.some((c: any) => c.nav_parent_id === p.id) && data.media.some((i: any) => i.category === p.path.split('/').at(-1) && i.width && i.height));
  assert.ok(index && category);
  const docs: string[] = [];
  for (const page of [index, category]) {
    page.content.show_page_header = false;
    // Isolate the empty title band; populated introductions are covered in page-title.test.ts.
    page.content.page_header = { ...page.content.page_header, intro: '' };
    const result = await bounded(renderSitePage({ ...data, path: page.path, imageUrl: (p: string) => 'http://fixture.test/' + basename(p) }), 'render gallery');
    assert.equal(result.kind, 'page'); if (result.kind === 'page') docs.push(result.html);
  }
  const assets = new Map<string, Buffer>(data.media.filter((i: any) => i.media_type === 'image').map((i: any) => ['/' + basename(i.file_path), readFileSync(new URL('../fixtures/mary/' + basename(i.file_path), import.meta.url))]));
  const cases = new Set<string>();
  await forEachScreen('about:blank', async (page, { size, motion }) => {
    cases.add(size.name + motion);
    await bounded(page.route('**/*', r => {
      const url = new URL(r.request().url()), asset = assets.get(url.pathname);
      return url.hostname === 'fixture.test' && asset ? r.fulfill({ status: 200, contentType: 'image/webp', body: asset }) : r.abort();
    }), 'local gallery images');
    for (const html of docs) {
      await page.setContent(html, { waitUntil: 'load', timeout: 10000 });
      await page.waitForFunction(() => [...document.images].every(i => i.complete && i.naturalWidth > 0), null, { timeout: 10000 });
      const h1 = page.getByRole('heading', { level: 1 });
      assert.equal(await bounded(h1.count(), 'accessible heading'), 1);
      const result = await bounded(h1.evaluate(h => {
        const r = h.getBoundingClientRect(), s = getComputedStyle(h);
        let accessible = true;
        for (let p: Element | null = h; p; p = p.parentElement) {
          const style = getComputedStyle(p);
          if (p.hasAttribute('hidden') || p.getAttribute('aria-hidden') === 'true' || style.display === 'none' || style.visibility === 'hidden') accessible = false;
        }
        return { accessible, first: h === document.querySelector('h1'), hidden: h.classList.contains('s-hidden'), width: r.width, height: r.height, clip: s.clip, clipPath: s.clipPath, position: s.position,
          band: h.parentElement!.getBoundingClientRect().height, gap: document.querySelector('main')!.getBoundingClientRect().top - document.querySelector('header')!.getBoundingClientRect().bottom,
          switchHeight: document.querySelector('.g-view-row')?.getBoundingClientRect().height ?? 0,
          overflow: document.documentElement.scrollWidth > innerWidth + 1 };
      }), 'gallery title geometry');
      assert.ok(result.accessible && result.first && result.hidden);
      assert.ok(result.width <= 1 && result.height <= 1 && (result.clip !== 'auto' || result.clipPath !== 'none'));
      assert.equal(result.position, 'absolute');
      // DES-GAL-4 adds only the 44px switch row to a nonempty category.
      // The hidden title itself must still reserve no band; collections are unchanged.
      assert.ok(result.switchHeight === 0 || result.switchHeight === 44);
      assert.ok(result.band <= 1 && Math.abs(result.gap - result.switchHeight) <= 1, 'no reserved title band beyond the view switch');
      assert.ok(!result.overflow);
    }
  });
  assert.equal(cases.size, 10);
});
