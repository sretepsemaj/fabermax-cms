import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { renderSitePage, wordsOnlyHome } from '../../src/site/route.ts';
import { fabermaxPages } from './fabermax-fixture.ts';

const mary = JSON.parse(readFileSync(new URL('./fixtures/mary/cms-live.json', import.meta.url), 'utf8'));
const text = (html: string) => (html.match(/<main[\s\S]*?<\/main>/)?.[0] ?? '').replace(/<script[\s\S]*?<\/script>/g, '')
  .replace(/<[^>]+>/g, ' ').replace(/&quot;/g, '"').replace(/\s+/g, ' ');

test('DES-HOM-4: every FaberMax page draws, words only, with every heading, paragraph and button', async () => {
  const pages = fabermaxPages();
  for (const page of pages) {
    const result = await renderSitePage({ ...mary, pages, media: [], path: page.path });
    assert.equal(result.kind, 'page', `${page.path}: ${JSON.stringify(result)}`);
    if (result.kind !== 'page') continue;
    const words = text(result.html);
    for (const section of page.content.sections) {
      const values = section.content.values;
      for (const key of ['title', 'body', 'text']) if (values[key]) assert.ok(words.includes(values[key]), `${page.path}: ${values[key]}`);
      for (const key of ['action', 'second_action']) if (values[key]) {
        assert.ok(words.includes(values[key].label), `${page.path}: ${values[key].label}`);
        assert.ok(result.html.includes(`href="${values[key].href.replaceAll('&', '&amp;')}"`) || result.html.includes(`href="${values[key].href}"`), `${page.path}: ${values[key].href}`);
      }
    }
  }
});

test('DES-HOM-4: a words-only Home hides its title when asked and needs no pictures', async () => {
  const pages = fabermaxPages(), home = pages.find((page: any) => page.path === '/');
  assert.equal(wordsOnlyHome(home), true);
  const hidden = await renderSitePage({ ...mary, pages, media: [], path: '/' });
  assert.equal(hidden.kind, 'page');
  if (hidden.kind === 'page') assert.match(hidden.html, /<h1 class="s-hidden">Home<\/h1>/);
  home.content.show_page_header = true;
  const shown = await renderSitePage({ ...mary, pages, media: [], path: '/' });
  if (shown.kind === 'page') assert.match(shown.html, /<h1>Home<\/h1>/);
});

test('DES-HOM-4: a Home without a words section is still a picture Home', async () => {
  const home = mary.pages.find((page: any) => page.path === '/');
  assert.equal(wordsOnlyHome(home), false);
  const pages = fabermaxPages().map((page: any) => page.path === '/' ? { ...page, content: { schema: 'page.sections.v1', sections: [] } } : page);
  const result = await renderSitePage({ ...mary, pages, media: [], path: '/' });
  assert.equal(result.kind, 'classic');
  // The picture Home's own checks apply: here it has neither a link nor pictures.
  if (result.kind === 'classic') assert.match(result.reason, /Home has no (usable link|available gallery pictures)/);
});

test('DES-HOM-4: a words-only Home cannot also hold doors', async () => {
  const pages = fabermaxPages();
  const home = pages.find((page: any) => page.path === '/');
  home.content.sections.push({ id: 'doors', type: 'slot_section', layout: 'slot_section.doorways', content: { values: { doors: [] } } });
  const result = await renderSitePage({ ...mary, pages, media: [], path: '/' });
  assert.equal(result.kind, 'classic');
});
