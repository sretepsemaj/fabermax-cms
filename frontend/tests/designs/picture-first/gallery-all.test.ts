import test from 'node:test';
import { pictureFirst } from '../../../src/designs/picture-first/skin/index.ts';
import assert from 'node:assert/strict';
import { renderSitePage } from '../../../src/designs/picture-first/site.ts';
import { renderNotFound } from '../../../src/designs/picture-first/templates/not-found.ts';
import { renderMediaCategory, renderMediaPiece } from '../../../src/designs/picture-first/templates/media/index.ts';
import { renderViewSwitch } from '../../../src/designs/picture-first/templates/media/view-switch.ts';
import { fromCms } from '../../../src/designs/picture-first/cms.ts';
import { galleryAllPaths } from '../../../src/designs/picture-first/gallery.ts';
import { gridFixture } from './gallery-all-fixture.ts';

test('DES-GAL-4: sharedHeader omits the optional switch; escaped switch is last outside Menu', () => {
  const data = gridFixture(), { site } = fromCms(data.site, data.pages, data.media);
  for (const skin of [site, { ...site, name: '<&\" Studio', logo: { src: '/logo?a=1&b=2', alt: '<Logo>' } }]) {
    for (const current of [undefined, '/work', '/work/studies', '/contact']) {
      assert.doesNotMatch(pictureFirst.sharedHeader(skin, current), /class="g-view"/);
      for (const all of [true, false]) {
        const anchor = renderViewSwitch('/work/studies?x=\"<&', all);
        const header = pictureFirst.sharedHeader(skin, current, { href: '/work/studies?x=\"<&', all });
        assert.ok(header.endsWith(anchor + '</nav></header>')); 
        assert.ok(header.includes('</details>' + anchor));
        assert.match(anchor, /href="\/work\/studies\?x=&quot;&lt;&amp;"/);
        assert.equal((anchor.match(/<rect /g) ?? []).length, all ? 4 : 1);
        assert.equal((anchor.match(/fill="none" stroke="currentColor" stroke-width="1.5"/g) ?? []).length, all ? 4 : 1);
        const label = all ? 'View all pictures' : 'Back to the gallery';
        assert.ok(anchor.includes(`aria-label="${label}" title="${label}"`));
        assert.match(anchor, /<svg viewBox="0 0 20 20"/);
        assert.doesNotMatch(anchor, /wide|g-view-row/);
      }
    }
  }
});

test('DES-GAL-4 DES-PCE-2: unchanged other documents and synthetic first middle last details without enquiries', async () => {
  const data = gridFixture();
  data.pages.push({ ...data.pages[4], id: 6, path: '/about', title: 'About', template: 'content' });
  for (const path of ['/', '/work', '/about', '/contact']) {
    const now = await renderSitePage({ ...data, path });
    assert.equal(now.kind, 'page'); if (now.kind !== 'page') throw Error(path);
    assert.doesNotMatch(now.html, /g-view|Ask about this piece/);
  }
  const missing = { ...data, path: '/missing' };
  assert.doesNotMatch(renderNotFound(missing), /g-view|Ask about this piece/);
  const empty = await renderSitePage({ ...data, path: '/work/empty' });
  assert.equal(empty.kind, 'page'); if (empty.kind === 'page') assert.doesNotMatch(empty.html, /g-view|g-ask|Ask about this piece/);
  for (const item of data.media) Object.assign(item, { size: '20 x 30 cm', materials: ['Ink'], price: '$125', description: 'An invented description.' });
  const { site, library } = fromCms(data.site, data.pages, data.media);
  const img = (i: { original: string }) => i.original, piece = (i: { id: string }) => '/piece/' + i.id;
  for (const index of [0, 1, 11]) {
    const content = { image: library.images[index].id, backLabel: 'Studies', backPath: '/work/studies' };
    const options = { href: (p: string) => '/prefix' + p };
    const now = await renderMediaPiece(site, library, content, img, piece, () => { throw Error('obsolete callback'); }, '/work/studies/piece', options);
    assert.doesNotMatch(now, /g-view|g-ask|Ask about this piece/);
    let position = now.indexOf('<h1>');
    for (const text of ['20 x 30 cm', 'Ink', '$125', 'An invented description.']) { const next = now.indexOf(`<p>${text}</p>`); assert.ok(next > position); position = next; }
    assert.equal(now.includes('← Previous'), index > 0); assert.equal(now.includes('Next →'), index < 11);
    assert.match(now, /href="\/prefix\/work\/studies">Back to Studies/);
    assert.equal(now, await renderMediaPiece(site, library, content, img, piece, undefined, '/work/studies/piece', options));
  }
});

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

test('DES-GAL-4 DES-PCE-2: only routable nonempty categories gain nav switches; motion scripts independent of switch', async () => {
  const data = gridFixture(), { site, library } = fromCms(data.site, data.pages, data.media);
  for (const show_page_header of [true, false]) {
    const content = { title: 'Studies', category: 'studies', show_page_header };
    const obsolete = () => { throw Error('obsolete ask callback'); };
    const draw = (current?: string) => renderMediaCategory(site, library, content, i => i.original, obsolete, current);
    const legacy = await draw('/work'), current = await draw('/work/studies');
    assert.match(current, /href="\/work\/studies\/all" aria-label="View all pictures"/);
    assert.doesNotMatch(current, /Ask about this piece|g-ask|g-view-row/);
    assert.deepEqual([...current.matchAll(/<script>([^]*?)<\/script>/g)].map(m => m[1]), [...legacy.matchAll(/<script>([^]*?)<\/script>/g)].map(m => m[1]));
    assert.doesNotMatch(legacy, /g-view|View all pictures/);
    for (const noRoute of ['/work', '/work/studies/extra']) assert.doesNotMatch(await draw(noRoute), /g-view/);
  }
});
