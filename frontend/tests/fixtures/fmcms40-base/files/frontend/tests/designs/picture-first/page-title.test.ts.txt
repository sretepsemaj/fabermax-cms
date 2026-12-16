import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { renderSitePage } from '../../../src/designs/picture-first/site.ts';
import { fromCms } from '../../../src/designs/picture-first/cms.ts';
import { mapSections } from '../../../src/designs/picture-first/sections.ts';
import { renderContentStory } from '../../../src/designs/picture-first/templates/content/story.ts';
import { renderMediaIndex, renderMediaCategory } from '../../../src/designs/picture-first/templates/media/index.ts';
import { renderContentStory as baseStory } from './title-base-story.ts';
import { site, library, imageUrl } from './templates/fixture.ts';
import { readingFixture } from './content-reading-fixture.ts';

const fixture = JSON.parse(readFileSync(new URL('../fixtures/mary/cms-live.json', import.meta.url), 'utf8'));
const part = (html: string, tag: string) => html.match(new RegExp(`<${tag}\\b[^>]*>[\\s\\S]*?</${tag}>`))?.[0];
async function render(data: typeof fixture, path: string, extra = {}) {
  const before = JSON.stringify(data);
  const result = await renderSitePage({ ...data, path, ...extra });
  assert.equal(result.kind, 'page');
  if (result.kind !== 'page') throw Error(JSON.stringify(result));
  assert.equal(JSON.stringify(data), before);
  return result.html;
}

test('DES-TTL-1: Mary Contact true and absent equal the frozen base; false keeps identity and sections', async () => {
  const data = structuredClone(fixture), contact = data.pages.find((p: any) => p.path === '/contact');
  delete contact.content.show_page_header;
  const translated = fromCms(data.site, data.pages, data.media), mapped = mapSections(contact, translated.library, data.media);
  const base = await baseStory(translated.site, mapped.library, mapped.story, i => i.original, d => d.original, '/contact');
  const expectedTitle = [contact.seo_title, data.site.seo_defaults?.title, contact.title].find(v => typeof v === 'string' && v.trim());
  const expected = base.replace(/<title>[^<]*<\/title>/, `<title>${expectedTitle}</title>`);
  assert.equal(await render(data, '/contact'), expected);
  contact.content.show_page_header = true;
  assert.equal(await render(data, '/contact'), expected);
  contact.content.show_page_header = false;
  const hidden = await render(data, '/contact');
  assert.match(hidden, /<h1 class="s-hidden">Contact<\/h1>/);
  assert.doesNotMatch(hidden.match(/<h1[^>]*>/)![0], /aria-hidden| hidden/);
  for (const tag of ['header', 'title', 'main', 'script', 'footer']) assert.equal(part(hidden, tag), part(expected, tag), tag);
  const options = { page: { description: 'Keep description', canonical: 'https://example.test/contact', lang: 'en' }, href: (p: string) => '/prefix' + p };
  const offMetadata = await render(data, '/contact', options);
  contact.content.show_page_header = true;
  const onMetadata = await render(data, '/contact', options);
  assert.deepEqual(offMetadata.match(/<(?:meta|link)\b[^>]*>/g), onMetadata.match(/<(?:meta|link)\b[^>]*>/g));
  assert.equal(part(offMetadata, 'header'), part(onMetadata, 'header'));
});

test('DES-TTL-1 DES-SUB-1: related navigation and populated introductions survive title-off', async () => {
  const { data } = readingFixture();
  const page = data.pages.find((p: any) => p.path === '/about');
  const on = await render(data, '/about');
  page.content.show_page_header = false;
  const off = await render(data, '/about');
  assert.match(on, /<h1 class="s-hidden">About<\/h1>/);
  assert.equal(part(off, 'section')?.replace(' s-title-empty', ''), part(on, 'section'));
  const content = { title: 'Page', intro: 'Introduction stays', sections: [], show_page_header: false };
  const html = await renderContentStory(site, library, content, imageUrl, d => d.original);
  assert.match(html, /<h1 class="s-hidden">Page<\/h1><p>Introduction stays<\/p>/);
  assert.doesNotMatch(html, /class="s-title s-title-empty"/);
});

test('DES-TTL-1: both gallery routes hide only the page heading; Home and pictures ignore the switch', async () => {
  const data = structuredClone(fixture);
  for (const page of data.pages.filter((p: any) => p.published && p.template === 'media')) {
    delete page.content.show_page_header;
    const absent = await render(data, page.path);
    page.content.show_page_header = true;
    assert.equal(await render(data, page.path), absent);
    page.content.show_page_header = false;
    const off = await render(data, page.path);
    assert.match(off, /<h1 class="s-hidden">/);
    for (const tag of ['main', 'header', 'title', 'script']) assert.equal(part(off, tag), part(absent, tag));
  }
  const baseline = structuredClone(fixture);
  for (const p of data.pages) p.content.show_page_header = false;
  assert.equal(await render(data, '/'), await render(baseline, '/'));
  const piece = data.media.find((i: any) => i.collection && i.category && i.slug && i.width && i.height);
  const path = `/${piece.collection}/${piece.category}/${piece.slug}`;
  assert.equal(await render(data, path), await render(baseline, path));
  const category = await renderMediaCategory(site, library, { title: 'Gallery', category: 'studies', intro: 'Gallery introduction', show_page_header: false }, imageUrl, () => '/contact');
  assert.match(category, /<h1 class="s-hidden">Gallery<\/h1><p>Gallery introduction<\/p>/);
  const index = await renderMediaIndex(site, library, { title: 'Index', categories: [], show_page_header: false }, imageUrl);
  assert.match(index, /<section class="s-title s-title-empty"><h1 class="s-hidden">Index<\/h1>/);
});
