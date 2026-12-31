import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { renderSitePage } from '../../src/site/route.ts';
import { fromCms, featuredPieces } from '../../src/site/read/cms.ts';
import { pagePhotos } from '../../src/site/read/page-photos.ts';

const fixture = JSON.parse(readFileSync(new URL('./fixtures/mary/cms.json', import.meta.url), 'utf8'));
const fresh = () => structuredClone(fixture);
const at = (data: any, path: string) => data.pages.find((p: any) => p.path === path);
const render = (path: string, data = fixture, extra = {}) => renderSitePage({ ...data, path, ...extra });
const html = async (path: string, data = fixture, extra = {}) => { const result = await render(path, data, extra); assert.equal(result.kind, 'page', JSON.stringify(result)); return result.kind === 'page' ? result.html : ''; };
const esc = (s: string) => s.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);
const classic = async (path: string, data: any, cause: RegExp) => { const result = await render(path, data); assert.equal(result.kind, 'classic'); if (result.kind === 'classic') { assert.ok(result.reason.includes(path)); assert.match(result.reason, cause); } };

test('DES-MAP-1: Mary routing, Featured selection, menu covers and collection-aware pieces', async () => {
  const home = await html('/');
  assert.match(home, /href="\/pastels"/);
  assert.doesNotMatch(home, /portrait.webp|Questions about a piece/);
  const { library } = fromCms(fixture.site, fixture.pages, fixture.media);
  for (const id of featuredPieces(fixture.media, library)) assert.ok(home.includes(esc(library.images.find(i => i.id === id)!.title)));
  const parent = at(fixture, '/pastels');
  const children = fixture.pages.filter((p: any) => p.published && p.nav_parent_id === parent.id && p.template === 'media').sort((a: any, b: any) => (a.nav_order ?? Infinity) - (b.nav_order ?? Infinity) || a.id - b.id);
  const covers = (doc: string) => [...doc.matchAll(/<a class="m-(?:cover|empty)" href="([^"]+)"/g)].map(m => m[1]);
  assert.deepEqual(covers(await html('/pastels')), children.map((p: any) => p.path));
  const four = fresh();
  for (const child of children) if (!four.media.some((i: any) => i.category === child.path.split('/').at(-1))) four.media.push({ ...four.media[0], id: 900 + child.id, category: child.path.split('/').at(-1), slug: 'extra' });
  four.pages.reverse(); assert.equal(covers(await html('/pastels', four)).length, 4);
  for (const item of fixture.media.filter((i: any) => i.category === 'landscapes')) assert.ok((await html('/pastels/landscapes')).includes(esc(item.title)));
  const path = '/pastels/giclees/chaco-series-no-74';
  const piece = await html(path);
  assert.match(piece, /Limited Edition of 65, Unframed/); assert.match(piece, /href="\/pastels\/giclees"/); assert.match(piece, /href="\/contact"/);
  assert.match(piece, /<title>Chaco Series no\. 74 — Mary Silverwood<\/title>/);
  const other = fresh(); other.media.find((i: any) => i.slug === 'chaco-series-no-74').collection = 'other';
  assert.deepEqual(await render(path, other), { kind: 'not_found' });
  assert.equal((await render('/other/giclees/chaco-series-no-74', other)).kind, 'page');
  const fallbacks = fresh(); fallbacks.pages = fallbacks.pages.filter((p: any) => p.path !== '/pastels/giclees');
  assert.match(await html(path, fallbacks), /href="\/pastels"/);
  fallbacks.pages = fallbacks.pages.filter((p: any) => p.path !== '/pastels' && p.template !== 'contact');
  const fallbackPiece = await html(path, fallbacks);
  assert.doesNotMatch(fallbackPiece, /Ask about this piece|g-ask/);
  assert.match(fallbackPiece, /href="\/">Back to Mary Silverwood/);
});

test('DES-MAP-2 DES-MAP-3: Mary saved sections, exact paragraphs, local photos and no mutation', async () => {
  const before = fresh();
  for (const path of ['/about', '/press', '/contact']) {
    // DES-CNT-2 year columns preserve prose and order across span boundaries.
    const doc = (await html(path)).replace(/<span class="c-year(?:-rest)?">|<\/span>/g, ''); let pos = doc.indexOf('<body');
    const count = (doc.match(/<img /g) ?? []).length; assert.equal(count, path === '/press' ? 0 : 1);
    for (const section of at(fixture, path).content.sections) {
      const v = section.content.values;
      const values: string[] = [];
      for (const key of ['eyebrow', 'title', 'intro']) if (v[key]) values.push(v[key]);
      if (section.layout === 'slot_section.contact_visit') for (const key of ['email', 'phone']) if (v[key]) values.push(v[key].label);
      if (v.story || v.body) values.push(...(v.story || v.body).split('\n\n'));
      if (section.layout !== 'slot_section.contact_visit' && v.action) values.push(v.action.label);
      for (const entry of v.links ?? []) { values.push((entry.link ?? entry).label); assert.ok(doc.includes(`href="${esc((entry.link ?? entry).href)}"`)); }
      for (const value of values) { const next = doc.indexOf(esc(value), pos); assert.ok(next >= pos, value); pos = next + esc(value).length; }
      if ((v.story || v.body)?.includes('\n\n')) for (const part of (v.story || v.body).split('\n\n')) assert.ok(doc.includes(`<p>${esc(part)}</p>`) || doc.includes(`<p class="c-year-row">${esc(part)}</p>`));
    }
    if (path === '/contact') { assert.match(doc, /<a href="mailto:joyce@joycerobins.com">/); assert.match(doc, /<a href="tel:[^"]+">/); assert.ok(doc.indexOf('class="c-contact-details"') < doc.indexOf('I started representing Mary')); }
  }
  assert.deepEqual(fixture, before);
  const alt = fresh(), portrait = alt.media.find((i: any) => i.file_path.endsWith('/portrait.webp'));
  assert.ok((await html('/about', alt)).includes(`alt="${esc(portrait.alt_text)}"`));
  portrait.alt_text = ' '; at(alt, '/about').content.sections[0].content.values.photo.alt = 'Section <&>';
  assert.ok((await html('/about', alt)).includes('alt="Section &lt;&amp;&gt;"'));
  at(alt, '/about').content.sections[0].content.values.photo.alt = '';
  assert.ok((await html('/about', alt)).includes(`alt="${esc(portrait.title)}"`));
  assert.deepEqual(await render('/site/site/' + portrait.slug, alt), { kind: 'not_found' });
  const gallery = fromCms(alt.site, alt.pages, alt.media).library;
  assert.ok(gallery.images.every(i => i.original !== portrait.file_path));
  const saved = structuredClone(gallery), local = pagePhotos(gallery, alt.media);
  const reused = { path: alt.media[0].file_path };
  const first = local.add(reused, '/about'), second = local.add(reused, '/about');
  assert.notEqual(first, second);
  assert.notEqual(first, gallery.images[0].id);
  assert.equal(local.library.images.find(i => i.id === first)!.piece, undefined);
  assert.equal(local.library.images.find(i => i.id === first)!.category, 'site');
  assert.deepEqual(gallery, saved);
});

test('DES-MAP-1 DES-MAP-2: explicit fallbacks and Home small libraries', async () => {
  assert.deepEqual(await render('/missing'), { kind: 'not_found' });
  const unpublished = fresh(); at(unpublished, '/about').published = false; assert.deepEqual(await render('/about', unpublished), { kind: 'not_found' });
  for (const change of [
    (p: any) => p.template = 'unknown',
    (p: any) => p.content.sections[0].layout = 'slot_section.unknown',
    (p: any) => p.content.sections[0].type = 'unknown',
    (p: any) => p.content.sections.push({ type: 'thumbnail_grid', layout: 'thumbnail_grid.grid', content: {} }),
  ]) { const data = fresh(); change(at(data, '/about')); await classic('/about', data, /unsupported/); }
  const interleaved = fresh(); at(interleaved, '/about').content.sections.push(structuredClone(at(interleaved, '/about').content.sections[0]));
  assert.equal((await render('/about', interleaved)).kind, 'page');
  const email = fresh(); delete at(email, '/contact').content.sections[0].content.values.email; const optionalEmail = await html('/contact', email); assert.doesNotMatch(optionalEmail, /href="mailto:/); assert.match(optionalEmail, /href="tel:/);
  for (const bad of ['absent', 'dimensions']) { const data = fresh(); const photo = data.media.find((i: any) => i.file_path.endsWith('/portrait.webp')); if (bad === 'absent') data.media = data.media.filter((i: any) => i !== photo); else photo.width = 0; await classic('/about', data, /photo|dimensions/); }
  for (const count of [0, 1, 2]) { const data = fresh(); data.media = data.media.filter((i: any) => i.media_role === 'media_image').slice(0, count); if (!count) await classic('/', data, /pictures/); else assert.equal((await render('/', data)).kind, 'page'); }
  const empty = fresh(); empty.media = []; assert.match(await html('/pastels', empty), /class="m-empty"/);
  const noLinks = fresh(); at(noLinks, '/').content.sections = []; assert.match(await html('/', noLinks), /See the work/);
  noLinks.pages = noLinks.pages.filter((p: any) => p.template !== 'media'); await classic('/', noLinks, /link/);
  const unsafe = fresh(); at(unsafe, '/press').content.sections[0].content.values.links[0].link.href = 'javascript:alert(1)'; await classic('/press', unsafe, /unsafe link/);
  const nonMail = fresh(); at(nonMail, '/contact').content.sections[0].content.values.email.href = 'https://example.test'; await classic('/contact', nonMail, /email/);
  const extra = fresh(); at(extra, '/about').content.sections[0].content.values.unmapped = 'Must not disappear'; await classic('/about', extra, /unmapped/);
});

test('DES-MAP-1: repeated categories stay in their collections and published headings win', async () => {
  const data = fresh();
  const item = data.media.find((i: any) => i.category === 'giclees');
  data.media.unshift({ ...item, id: 999, collection: 'other', title: 'Other collection piece' });
  const gallery = await html('/pastels/giclees', data);
  assert.ok(!gallery.includes('Other collection piece'));
  const piece = await html('/pastels/giclees/' + item.slug, data);
  assert.ok(!piece.includes('/other/giclees/'));
  at(data, '/pastels/giclees').content.page_header.heading = 'Gallery <heading>';
  assert.match(await html('/pastels/giclees/' + item.slug, data), /Back to Gallery &lt;heading&gt;/);
  at(data, '/pastels/giclees').content.page_header.heading = ' ';
  assert.match(await html('/pastels/giclees/' + item.slug, data), /Back to Giclees/);
  const children = data.pages.filter((p: any) => p.nav_parent_id === at(data, '/pastels').id);
  children[0].published = false;
  const index = await html('/pastels', data);
  assert.ok(!index.includes(`class="m-cover" href="${children[0].path}"`));
});

test('DES-MAP-2: R4-001 a saved picture link is not drawn, so the page does not draw', async () => {
  const data = fresh();
  at(data, '/about').content.sections = [{ type: 'slot_section', layout: 'slot_section.feature_split', content: { values: {
    title: 'Heading', story: 'Saved body', photo: { path: '/media/mary/portrait.webp', link: { label: 'Saved destination', href: '/press' } },
  } } }];
  await classic('/about', data, /section 1.*photo \/media\/mary\/portrait.webp.*link/);
});

test('DES-ONE-5: an older section type is not drawn', async () => {
  for (const [type, layout, content] of [
    ['content_hero', 'centered', { headline: 'Heading', body: 'Saved body' }],
    ['image_link_text', 'image_left', { heading: 'Heading', body: 'Saved body', image: { path: '/media/mary/portrait.webp' } }],
    ['rich_text', 'default', { heading: 'Notes', body: 'Notes body' }],
    ['contact_intro', 'left', { heading: 'Typed contact', body: 'Typed words' }],
    ['contact_details', 'left', { email: 'typed@example.test' }],
  ] as const) {
    const data = fresh();
    at(data, '/about').content.sections = [{ type, layout: `${type}.${layout}`, content }];
    await classic('/about', data, /section 1.*unsupported type\/layout/);
  }
});

test('DES-MAP-1: R4-002 invalid double-slash links fall back without masking programming errors', async () => {
  for (const href of ['//', '/press//']) {
    for (const path of ['/press', '/contact']) {
      const data = fresh();
      if (path === '/press') at(data, path).content.sections[0].content.values.links[0].link.href = href;
      else at(data, path).content.sections[0].content.values.email.href = href;
      await classic(path, data, /section 1.*unsafe link/);
    }
    const data = fresh();
    at(data, '/').content.sections = [{ type: 'slot_section', layout: 'slot_section.feature_split', content: { values: { action: { label: 'Invalid saved link', href } } } }];
    const doc = await html('/', data);
    assert.match(doc, /See the work/);
    assert.doesNotMatch(doc, /Invalid saved link/);
  }
  for (const key of ['href', 'imageUrl']) {
    const failure = new Error(`Programming failure in ${key}`);
    await assert.rejects(render('/about', fixture, { [key]: () => { throw failure; } }), error => error === failure);
  }
});

test('DES-MAP-2: picture, contact and text sections draw their saved fields', async () => {
  const data = fresh();
  at(data, '/about').content.sections = [{ type: 'slot_section', layout: 'slot_section.feature_split', content: { values: { title: 'Typed image', story: 'Typed body', photo: { path: '/media/mary/portrait.webp' } } } }];
  assert.match(await html('/about', data), /Typed image/);
  at(data, '/contact').content.sections = [at(data, '/contact').content.sections[0],
    { type: 'slot_section', layout: 'slot_section.contact_visit', content: { values: { email: { label: 'typed@example.test', href: 'mailto:typed@example.test' }, phone: { label: '1234', href: 'tel:1234' }, address: 'Typed location' } } },
    { type: 'slot_section', layout: 'slot_section.text', content: { values: { title: 'Typed contact', body: 'Typed paragraph one\n\nTyped paragraph two' } } },
  ];
  const doc = await html('/contact', data);
  for (const text of ['mailto:typed@example.test', '1234', 'Typed location', '<p>Typed paragraph one</p>', '<p>Typed paragraph two</p>']) assert.ok(doc.includes(text));
  assert.ok(doc.indexOf('Typed location') < doc.indexOf('Typed contact'));
});

test('DES-MAP-2 DES-PAG-1: saved sections, escaping, SEO precedence and prefixed context', async () => {
  const data = fresh();
  at(data, '/about').content.sections = [
    { type: 'slot_section', layout: 'slot_section.feature_split', content: { values: { eyebrow: 'Typed', title: 'Title <&>', story: '  First <part>  \n\nSecond & part', photo: { path: '/media/mary/portrait.webp' }, action: { label: 'Press', href: '/press' } } } },
    { type: 'slot_section', layout: 'slot_section.text', content: { values: { title: 'Notes', body: 'Notes body' } } },
  ];
  const doc = await html('/about', data); assert.match(doc, /Title &lt;&amp;&gt;/); assert.ok(doc.includes('<p>  First &lt;part&gt;  </p>')); assert.ok(doc.indexOf('Second &amp; part') < doc.indexOf('Notes body'));
  const page = at(data, '/pastels'); page.seo_title = 'Page <SEO>'; data.site.seo_defaults.title = 'Site <SEO>';
  for (const expected of ['Page &lt;SEO&gt;', 'Site &lt;SEO&gt;', 'Pastels', 'Mary Silverwood']) { assert.ok((await html('/pastels', data)).includes(`<title>${expected}</title>`)); if (page.seo_title) page.seo_title = ''; else if (data.site.seo_defaults.title) data.site.seo_defaults.title = ''; else page.title = ''; }
  for (const path of ['/', '/pastels', '/pastels/landscapes', '/pastels/giclees/chaco-series-no-74', '/about', '/press', '/contact']) {
    const doc = await html(path, fixture, { page: { lang: 'en', description: 'Description <&>' }, href: (p: string) => '/base' + p, imageUrl: (p: string) => '/base' + p });
    assert.match(doc, /<html lang="en">/); assert.match(doc, /Description &lt;&amp;&gt;/);
    assert.doesNotMatch(doc, /href="\/(?!base)/); assert.doesNotMatch(doc, /src="\/(?!base)/); assert.doesNotMatch(doc, /\/base\/base/);
    if (path === '/') assert.doesNotMatch(doc.match(/data-slides="([^"]*)"/)![1], /&quot;src&quot;:&quot;\/(?!base)/);
  }
});
