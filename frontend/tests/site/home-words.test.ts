import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { renderSitePage, wordsOnlyHome } from '../../src/site/route.ts';

const mary = JSON.parse(readFileSync(new URL('./fixtures/mary/cms-live.json', import.meta.url), 'utf8'));
const content = JSON.parse(readFileSync(new URL('../../../ops/sites/fabermax.json', import.meta.url), 'utf8'));
const text = (html: string) => (html.match(/<main[\s\S]*?<\/main>/)?.[0] ?? '').replace(/<script[\s\S]*?<\/script>/g, '')
  .replace(/<[^>]+>/g, ' ').replace(/&quot;/g, '"').replace(/\s+/g, ' ');

/** The pages as backend/app/utils/scripts/apply_site_content.py saves them. */
function fabermaxPages() {
  return content.pages.map((page: any, n: number) => {
    const slug = page.path.replace(/^\/|\/$/g, '').replaceAll('-', '_') || 'home';
    const sections = page.sections.map((section: any, i: number) => {
      const values = { ...section.content.values };
      for (const key of ['action', 'second_action']) if (values[key]) values[key] = {
        label: values[key].label, target_type: 'external_url', page_id: null,
        href: values[key].href === '$invite' ? content.invite_href : values[key].href,
      };
      return { id: `sec_${slug}_${i + 1}`, type: section.type, layout: section.layout, content: { values } };
    });
    return { id: 900 + n, title: page.title, path: page.path, template: page.template, published: true, show_in_nav: true,
      nav_label: page.nav_label, nav_order: page.nav_order, nav_parent_id: null, seo_title: page.seo_title,
      content: { schema: 'page.sections.v1', sections, ...('show_page_header' in page ? { show_page_header: page.show_page_header } : {}) } };
  });
}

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
