import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { renderSitePage } from '../../../src/designs/picture-first/site.ts';
import { renderMediaIndex } from '../../../src/designs/picture-first/templates/media/index.ts';
import { fromCms } from '../../../src/designs/picture-first/cms.ts';
import { legacyDefaultHome } from './legacy-home.ts';
import { baseSite, assertDocument } from './navigation-base.ts';
import { fixture, own, strip, at, html, slides, emptyGallery, emptyPath, emptyTitle, emptyIntro, children, decode } from './home-gallery-fixture.ts';

// Full-document hashes captured from the untouched contract base before implementation.
const base = { '/': 'b843e3b70f67d57fd966586ea69e9f6edd9016aebb7fae8b1ffdcf00a7377a6e', '/pastels': '786feadbf68ab93daf48fed36a9c0d66218415c976f2413096d9d76a52db2729', '/pastels/landscapes': '62f94b75c0826a8bf853598a84c5c41c63d70c53b233af829c185c18a3195f36' };
test('DES-TPL-1 DES-CMS-2: complete base Featured, pictured index and category bytes', async () => {
  for (const [path, digest] of Object.entries(base)) {
    const document = await html(fixture, path);
    const hash = (value: string) => createHash('sha256').update(value).digest('hex');
    if (path === '/pastels/landscapes') {
      const original = await baseSite.renderSitePage({ ...fixture, path });
      assert.equal(original.kind, 'page');
      assert.equal(hash(original.html), '451d273d86eda0a10ea7c0d2836b11db69cb6dbf5cafb7370283372ced9dc5a0');
      assert.equal(hash(document), '0ea9d3e79531bdb0536655d5e1aa88015b3331d3f39b4532a9881dd62410967b');
      assertDocument(document, original.html);
    } else assert.equal(hash(path === '/' ? legacyDefaultHome(document) : document), digest);
  }
  const data = structuredClone(fixture); at(data, '/').content.sections.unshift(strip([]));
  assert.equal(await html(data, '/'), await html(fixture, '/'));
});

test('DES-HOM-1 DES-MAP-1: first nonempty strip, independent fields, callbacks, links and immutable public photos', async () => {
  for (const count of [1, 8, 12]) {
    const { data, rows } = own(count);
    const doc = await html(data, '/', { imageUrl: (p: string) => '/images' + p, href: (p: string) => '/base' + p, page: { lang: 'en', description: 'Own description <&>' } });
    const payload = slides(doc); assert.equal(payload.length, count);
    payload.forEach((slide: any, i: number) => {
      const media = data.media.find((m: any) => m.file_path === rows[i].photo.path);
      assert.deepEqual(slide, { src: '/images' + media.file_path, alt: rows[i].photo.alt, width: media.width, height: media.height, ...(rows[i].title ? { title: rows[i].title } : {}), ...(rows[i].label ? { label: rows[i].label } : {}) });
    });
    assert.match(doc, /href="\/base\/pastels">Browse saved work<\/a>/);
    assert.match(doc, /<html lang="en">/); assert.match(doc, /Own description &lt;&amp;&gt;/);
    assert.doesNotMatch(doc, /Later strip|Do not select item link|<h2><\/h2>|<p class="g-eyebrow"><\/p>/);
    assert.ok(doc.includes('Own photo 1 &lt;&amp;&gt;&quot;'));
    assert.equal(fromCms(data.site, data.pages, data.media).library.images.length, 0);
    assert.deepEqual(await renderSitePage({ ...data, path: '/site/site/own-photo' }), { kind: 'not_found' });
  }
  const { data, rows } = own();
  at(data, '/').content.sections[1].content.values.photos = [rows[2], rows[0], rows[2]];
  const selected = slides(await html(data, '/')); assert.deepEqual(selected.map((s: any) => s.alt), [rows[2].photo.alt, rows[0].photo.alt, rows[2].photo.alt]);
  assert.match(await html(data, '/'), /<p class="g-eyebrow">Label 3 &lt;&amp;&gt;<\/p>/);
  assert.doesNotMatch((await html(data, '/')).split('<script>')[0], /<h2>/);
  // Top-level link selection is unchanged; absent actions retain the gallery fallback.
  at(data, '/').content.sections.unshift({ type: 'slot_section', layout: 'slot_section.feature_split', content: { values: { action: { label: 'First link', href: '/about' } } } });
  assert.match(await html(data, '/'), /href="\/about">First link/);
  at(data, '/').content.sections = [strip(rows)];
  assert.match(await html(data, '/'), /href="\/pastels">See the work/);
});

test('DES-HOM-1: selected broken photos fail explicitly rather than falling back to Featured', async () => {
  const changes: [string, (d: any, rows: any[]) => void, RegExp][] = [
    ['thirteen', (d) => at(d, '/').content.sections[1].content.values.photos = own(13).rows, /twelve|12/],
    ['path', (_, r) => delete r[1].photo.path, /picture 2.*path/],
    ['blank path', (_, r) => r[1].photo.path = ' ', /picture 2.*path/],
    ['alt', (_, r) => delete r[1].photo.alt, /picture 2.*alt/],
    ['blank alt', (_, r) => r[1].photo.alt = ' ', /picture 2.*alt/],
    ['unmatched', (_, r) => r[1].photo.path = '/missing.webp', /picture 2.*media/],
    ['null entry', (_, r) => r[1] = null, /picture 2.*path/],
  ];
  for (const value of [null, 0, -1, 1.5, '20', NaN]) for (const dimension of ['width', 'height']) changes.push([dimension, (d, r) => d.media.find((m: any) => m.file_path === r[1].photo.path)[dimension] = value, /picture 2.*dimensions/]);
  for (const [label, change, problem] of changes) {
    const { data, rows } = own(); change(data, rows);
    const before = structuredClone(data), result = await renderSitePage({ ...data, path: '/' });
    assert.equal(result.kind, 'classic', label);
    if (result.kind === 'classic') { assert.match(result.reason, /Home section 2/); assert.match(result.reason, problem); }
    assert.deepEqual(data, before);
  }
});

test('DES-GAL-1 DES-TTL-1: empty introductions, ordered name-only covers, all-empty and invalid references', async () => {
  const data = emptyGallery(), doc = await html(data, emptyPath);
  assert.ok(doc.includes(`<h1>${emptyTitle}</h1>`)); assert.ok(doc.includes(emptyIntro));
  assert.doesNotMatch(doc.slice(doc.indexOf('<body')), /data-gallery-stage|data-gallery-track|<script>/);
  const covers = (doc: string) => [...doc.match(/<main[^>]*>([^]*?)<\/main>/)![1].matchAll(/<a[^>]*href="([^"]+)"[^>]*>([^]*?)<\/a>/g)];
  let links = covers(await html(data, '/pastels'));
  assert.deepEqual(links.map(m => m[1]), children(data).map((p: any) => p.path));
  const empty = links.find(m => m[1] === emptyPath)!; assert.ok(empty[2].includes(emptyTitle)); assert.doesNotMatch(empty[2], /<img/);
  at(data, emptyPath).content.show_page_header = false;
  const hidden = await html(data, emptyPath); assert.match(hidden, /<h1 class="s-hidden">/); assert.ok(hidden.includes(emptyIntro));
  data.media = data.media.filter((m: any) => m.collection !== 'pastels');
  links = covers(await html(data, '/pastels', { href: (p: string) => '/prefix' + p }));
  assert.deepEqual(links.map(m => m[1]), children(data).map((p: any) => '/prefix' + p.path));
  for (const [i, link] of links.entries()) { assert.doesNotMatch(link[2], /<img/); assert.ok(decode(link[2]).includes(children(data)[i].nav_label || children(data)[i].title)); }
  const broken = emptyGallery();
  for (const m of broken.media) if (m.category === 'landscapes') m.width = 0;
  for (const path of ['/pastels', '/pastels/landscapes']) {
    const result = await renderSitePage({ ...broken, path }); assert.equal(result.kind, 'classic');
    if (result.kind === 'classic') assert.match(result.reason, /dimensions/);
  }
  const { site, library } = fromCms(fixture.site, fixture.pages, fixture.media);
  for (const image of ['', 'missing', null]) await assert.rejects(renderMediaIndex(site, library, { title: 'Index', categories: [{ name: 'Bad cover', path: '/bad', image: image as any }] }, i => i.original), /image/);
});
