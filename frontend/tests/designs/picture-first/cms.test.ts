import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import type { MediaPublicItem } from '../../../src/features/media/core/types.ts';
import type { CmsPage } from '../../../src/features/pages/core/types.ts';
import type { SiteConfig } from '../../../src/features/siteConfig/core/types.ts';
import { pictureFirst } from '../../../src/designs/picture-first/skin/index.ts';
import { fromCms, featuredPieces } from '../../../src/designs/picture-first/cms.ts';

const fixture: { site: SiteConfig; pages: CmsPage[]; media: MediaPublicItem[] } = JSON.parse(readFileSync(new URL('../fixtures/mary/cms.json', import.meta.url), 'utf8'));
const convert = (media: any = fixture.media, pages: any = fixture.pages, site: any = fixture.site) => fromCms(site, pages, media);

test('DES-CMS-1: Mary exact details, public order, labels and immutable input', () => {
  const saved = structuredClone(fixture);
  const { site, library, problems } = convert();
  assert.deepEqual(problems, []);
  assert.equal(site.name, 'Mary Silverwood');
  assert.equal(site.tagline, '');
  assert.deepEqual(site.nav.map(n => n.label), ['Pastels', 'About', 'Press', 'Contact']);
  assert.equal(library.images[0].piece?.price, '$ 4,600 - framed');
  assert.equal(library.images[2].piece?.size, '24" X 20"');
  assert.equal(library.images[2].piece?.medium, 'Giclee on Paper');
  for (const [i, image] of library.images.entries()) {
    const item = fixture.media[i];
    const categoryPage = fixture.pages.find(p => p.published && p.template === 'media' && p.path === `/${item.collection}/${item.category}`);
    const heading = (categoryPage?.content as any)?.page_header?.heading;
    assert.deepEqual(image, { ...(categoryPage ? { categoryLabel: typeof heading === 'string' && heading.trim() ? heading : categoryPage.title } : {}), id: String(item.id), original: item.file_path, width: item.width, height: item.height, title: item.title, category: item.category, alt: item.alt_text, piece: { medium: item.materials.join(', '), size: item.size, price: item.price, ...(typeof item.description === 'string' && item.description.trim() ? { description: item.description } : {}) } });
  }
  assert.deepEqual(convert([...fixture.media].reverse()).library.images.map(i => i.id), ['6','5','4','3','2','1']);
  assert.deepEqual(fixture, saved);
});

test('DES-CMS-1: eligibility precedes ordered dimension diagnostics', () => {
  const item = fixture.media[0];
  for (const patch of [{ media_type: 'document' }, { media_role: 'content_image' }, { collection: null }, { collection: ' ' }, { category: '\t' }, { category: null }, { slug: '' }, { slug: ' ' }]) {
    assert.deepEqual(convert([{ ...item, ...patch, width: null }]).library.images, []);
    assert.deepEqual(convert([{ ...item, ...patch, width: null }]).problems, []);
  }
  for (const key of ['width', 'height']) for (const value of [undefined, null, 0, -1, 1.5, NaN, Infinity, '1500']) {
    const result = convert([{ ...item, [key]: value }]);
    assert.deepEqual(result.library.images, []);
    assert.deepEqual(result.problems, [`${item.title}: no width or height`]);
  }
  assert.deepEqual(convert(fixture.media.map(m => ({ ...m, width: null }))).problems, fixture.media.filter(m => m.media_role === 'media_image').map(m => `${m.title}: no width or height`));
});

test('DES-CMS-1: optional details and tagline preserve only intended whitespace', () => {
  const item = fixture.media[0];
  const image = convert([{ ...item, materials: [' Oil ', '', '\t', ' Giclee on Paper '], size: ' 24" X 20" ', price: ' $ 4,600 - framed ', alt_text: ' Alt ', category: ' Desert ' }]).library.images[0];
  assert.deepEqual(image.piece, { medium: 'Oil, Giclee on Paper', size: ' 24" X 20" ', price: ' $ 4,600 - framed ' });
  assert.equal(image.alt, ' Alt '); assert.equal(image.category, ' Desert ');
  for (const value of [null, undefined, '', '\t ']) {
    const image = convert([{ ...item, materials: [], size: value, price: value, alt_text: value }]).library.images[0];
    assert.deepEqual(image.piece, {}); assert.equal(image.alt, item.title);
    assert.equal(convert(undefined, undefined, { ...fixture.site, seo_defaults: { description: value } }).site.tagline, '');
  }
  assert.equal(convert(undefined, undefined, { ...fixture.site, identity: { ...fixture.site.identity, tagline: ' Painter & maker \n' }, seo_defaults: { description: 'Ignored SEO' } }).site.tagline, 'Painter & maker');
});

test('DES-SET-2: identity tagline ignores SEO and existing skin omits empty lines', () => {
  for (const tagline of [undefined, null, '', ' \n', '  Art & craft  ']) {
    const site = { ...fixture.site, identity: { ...fixture.site.identity, tagline }, seo_defaults: { description: 'Never a tagline' } };
    const translated = convert(undefined, undefined, site).site;
    assert.equal(translated.tagline, tagline?.trim() || '');
    const html = pictureFirst.homeHeader(translated);
    assert.ok(!html.includes('Never a tagline'));
    if (translated.tagline) assert.ok(html.includes('Art &amp; craft'));
    else assert.ok(!html.includes('<p'));
  }
});

test('DES-CMS-1: navigation filtering, ties, missing orders and labels', () => {
  const base = fixture.pages.find(p => p.published && p.show_in_nav && p.nav_parent_id == null);
  const pages = [{ ...base, id: 22, title: 'Last', nav_label: null, nav_order: null }, { ...base, id: 12, nav_label: ' Later ', nav_order: 4 }, { ...base, id: 8, title: 'Tie first', nav_label: ' ', nav_order: 4 }, { ...base, id: 21, title: 'Missing', nav_label: '', nav_order: undefined }, { ...base, id: 1, nav_label: 'First label', nav_order: 0 }, { ...base, published: false }, { ...base, show_in_nav: false }, { ...base, nav_parent_id: 1 }];
  const saved = structuredClone(pages);
  assert.deepEqual(convert(undefined, pages).site.nav.map(n => n.label), ['First label', 'Tie first', ' Later ', 'Missing', 'Last']);
  assert.deepEqual(pages, saved);
});

test('DES-CMS-2: zero, two, three, seven Featured, filtering and small libraries', () => {
  for (const [chosen, expected] of [[[], ['1','2','3']], [[5,6], ['5','6','1']], [[2,4,6], ['2','4','6']]] as [number[], string[]][]) {
    const items = fixture.media.map(m => ({ ...m, is_featured: chosen.includes(m.id) }));
    assert.deepEqual(featuredPieces(items, convert(items).library), expected);
  }
  const seven = [...fixture.media, { ...fixture.media[0], id: 7 }].map(m => ({ ...m, is_featured: true }));
  assert.deepEqual(featuredPieces(seven, convert(seven).library), ['1','2','3','4','5','6']);
  const filtered = seven.map(m => m.id === 1 ? { ...m, slug: '' } : m.id === 2 ? { ...m, width: null } : m);
  assert.deepEqual(featuredPieces(filtered, convert(filtered).library), ['3','4','5','6','7']);
  for (const count of [0,1,2]) {
    const items = seven.slice(0, count);
    assert.deepEqual(featuredPieces(items, convert(items).library), items.map(m => String(m.id)));
  }
  const library = convert([...seven].reverse()).library;
  assert.deepEqual(featuredPieces(seven, library), ['7','6','5','4','3','2']);
  assert.equal(new Set(featuredPieces(seven, { ...library, images: [...library.images, ...library.images] })).size, 6);
});
