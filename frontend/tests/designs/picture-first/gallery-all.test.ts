import test from 'node:test';
import assert from 'node:assert/strict';
import { renderSitePage } from '../../../src/designs/picture-first/site.ts';
import { renderMediaCategory } from '../../../src/designs/picture-first/templates/media/index.ts';
import { renderViewSwitch, viewSwitchStyles } from '../../../src/designs/picture-first/templates/media/view-switch.ts';
import { fromCms } from '../../../src/designs/picture-first/cms.ts';
import { galleryAllPaths } from '../../../src/designs/picture-first/gallery.ts';
import { gridFixture } from './gallery-all-fixture.ts';

const path = '/work/studies/all';
test('DES-GAL-3: route eligibility, legacy all precedence, order, isolation, head and explicit failures', async () => {
  const data = gridFixture(), before = structuredClone(data);
  const result = await renderSitePage({ ...data, path, href: p => '/prefix' + p, imageUrl: p => '/prefix' + p, page: { canonical: 'https://example.test/prefix' + path, title: 'Do not reuse gallery SEO', lang: 'en' } });
  assert.equal(result.kind, 'page'); if (result.kind !== 'page') return;
  assert.match(result.html, /<title>Studies — all pictures \| Grid Studio<\/title>/);
  assert.match(result.html, /name="description" content="All pictures in Studies/);
  assert.match(result.html, /rel="canonical" href="https:\/\/example.test\/prefix\/work\/studies\/all"/);
  assert.doesNotMatch(result.html, /<script|data-gallery-track/);
  const main = result.html.match(/<main[^>]*>([^]*?)<\/main>/)![1];
  assert.deepEqual([...main.matchAll(/<a href="([^"]+)"/g)].map(m => m[1]), data.media.map(m => '/prefix/work/studies/' + m.slug));
  for (const m of data.media) { assert.ok(main.includes(`src="/prefix${m.file_path}"`)); assert.ok(main.includes(`width="${m.width}" height="${m.height}"`)); assert.ok(main.includes(m.title.replace('<&>', '&lt;&amp;&gt;'))); }
  assert.deepEqual(data, before);
  for (const absent of ['/work/all', '/work/empty/all', '/no/gallery/all', path + '/extra']) assert.equal((await renderSitePage({ ...data, path: absent })).kind, 'not_found');
  for (const change of [(d: any) => d.pages[2].published = false, (d: any) => d.media = [], (d: any) => d.pages[2].template = 'content', (d: any) => d.pages.push({ ...d.pages[3], id: 8, nav_parent_id: 3 })]) {
    const d = gridFixture(); change(d); assert.equal((await renderSitePage({ ...d, path })).kind, 'not_found'); assert.ok(!galleryAllPaths(d.pages, d.media).includes(path));
  }
  const legacy = gridFixture(); legacy.media[0].slug = 'all';
  const collision = await renderSitePage({ ...legacy, path }); assert.equal(collision.kind, 'page');
  if (collision.kind === 'page') { assert.match(collision.html, /class="g-all"/); assert.ok(collision.html.includes('Study 12 &lt;&amp;&gt;')); assert.ok(collision.html.includes('href="/work/studies/all"><img')); }
  assert.equal(legacy.media[0].slug, 'all'); assert.deepEqual(galleryAllPaths(legacy.pages, legacy.media), [path]);
  for (const field of ['width', 'height', 'title', 'file_path']) {
    const broken = gridFixture(); broken.media[4][field] = field === 'width' || field === 'height' ? 0 : '';
    assert.equal((await renderSitePage({ ...broken, path })).kind, 'classic', field);
    assert.deepEqual(galleryAllPaths(broken.pages, broken.media), [path]);
  }
  const isolated = gridFixture(); isolated.media.push({ ...isolated.media[0], id: 90, collection: 'other', title: 'Foreign collection' }, { ...isolated.media[1], id: 91, media_role: 'site_image', title: 'Site photo' });
  const doc = await renderSitePage({ ...isolated, path }); assert.equal(doc.kind, 'page'); if (doc.kind === 'page') assert.doesNotMatch(doc.html, /Foreign collection|Site photo/);
});

test('DES-GAL-4: only routable nonempty categories gain exact additive markup and CSS; script bytes unchanged', async () => {
  const data = gridFixture(), { site, library } = fromCms(data.site, data.pages, data.media);
  for (const show_page_header of [true, false]) {
    const content = { title: 'Studies', category: 'studies', show_page_header };
    const draw = (current?: string) => renderMediaCategory(site, library, content, i => i.original, () => '/contact', current);
    const legacy = await draw('/work'), current = await draw('/work/studies');
    assert.equal(current.replace(viewSwitchStyles, '').replace(renderViewSwitch('/work/studies/all', true), ''), legacy);
    assert.deepEqual([...current.matchAll(/<script>([^]*?)<\/script>/g)].map(m => m[1]), [...legacy.matchAll(/<script>([^]*?)<\/script>/g)].map(m => m[1]));
    assert.doesNotMatch(legacy, /g-view|View all pictures/);
    for (const noRoute of ['/work', '/work/studies/extra']) assert.doesNotMatch(await draw(noRoute), /g-view/);
  }
});
