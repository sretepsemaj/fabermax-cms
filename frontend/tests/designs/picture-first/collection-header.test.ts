import test from 'node:test';
import assert from 'node:assert/strict';
import { renderMediaIndex, renderMediaCategory } from '../../../src/designs/picture-first/templates/media/index.ts';
import { renderSitePage } from '../../../src/designs/picture-first/site.ts';
import { normalizeImageTemplateContent } from '../../../src/features/pages/templates/media/schema/content.ts';
import { projectMedia } from '../../../src/designs/picture-first/draws.ts';
import { forEachScreen, bounded } from './screens/screen-helper.ts';

const site = { name: 'Synthetic Studio', tagline: '', nav: [] };
const library = { site: 'synthetic', images: [] };
const categories = [{ name: 'Empty gallery', path: '/work/empty' }];
const links = [{ label: 'Outside <&> collection', href: 'https://outside.example/?x=1&y=2' }, { label: 'Studio notes', href: '/media/notes.pdf' }];
const intro = 'Own collection words before covers.';

test('DES-GAL-2: optional header bytes, safety, callbacks, normalization and CMS routing', async () => {
  for (const show_page_header of [true, false]) {
    const base = { title: 'Collection', categories, show_page_header };
    assert.equal(await renderMediaIndex(site, library, base, () => ''), await renderMediaIndex(site, library, { ...base, intro: '', links: [] }, () => ''));
  }
  const doc = await renderMediaIndex(site, library, { title: 'Collection', categories, intro: '<script>unsafe</script>', links }, () => '', '/work', { href: path => '/prefix' + path });
  assert.ok(doc.includes('&lt;script&gt;unsafe&lt;/script&gt;'));
  assert.ok(doc.includes('Outside &lt;&amp;&gt; collection'));
  assert.ok(doc.includes('href="/prefix/media/notes.pdf"'));
  assert.ok(doc.includes('href="https://outside.example/?x=1&amp;y=2"'));
  for (const href of ['javascript:alert(1)', 'data:text/html,test', 'mailto:a@example.test', '//outside.example', '/../bad', 'https://']) {
    await assert.rejects(renderMediaIndex(site, library, { title: 'Collection', categories, links: [{ label: 'Bad', href }] }, () => ''));
  }
  await assert.rejects(renderMediaIndex(site, library, { title: 'Collection', categories, links: [{ label: ' ', href: '/notes' }] }, () => ''));
  assert.ok((await renderMediaCategory(site, library, { title: 'Empty', category: 'empty', intro, links }, () => '', () => '')).includes('Outside &lt;&amp;&gt; collection'));
  const content = { show_page_header: false, page_header: { heading: 'Collection', intro, links } };
  assert.deepEqual(projectMedia(normalizeImageTemplateContent(content)), content);
  assert.ok(!('links' in normalizeImageTemplateContent({}).page_header));
  const page = { id: 1, path: '/work', title: 'Collection', template: 'media', published: true, nav_parent_id: null, content };
  const result = await renderSitePage({ site: { identity: { site_name: site.name, page_design: 'picture_first' } }, pages: [page, { ...page, id: 2, path: '/work/empty', title: 'Empty', nav_parent_id: 1, content: {} }], media: [], path: '/work' } as any);
  assert.equal(result.kind, 'page');
  if (result.kind === 'page') { assert.ok(result.html.includes(intro)); assert.ok(result.html.includes('Studio notes')); }
});

test('DES-GAL-2: collection words and links precede covers on five screens with hidden title', { timeout: 90000 }, async () => {
  const documents = await Promise.all([true, false].map(show_page_header => renderMediaIndex(site, library, { title: 'Collection', categories, intro, links, show_page_header }, () => '')));
  const seen = new Set();
  await forEachScreen('about:blank', async (page, { size }) => {
    seen.add(size.name);
    await bounded(page.route('**/*', route => route.abort()), 'offline');
    for (const [index, html] of documents.entries()) {
      await page.setContent(html, { waitUntil: 'load', timeout: 10000 });
      const geometry = await bounded(page.evaluate(() => {
        const title = document.querySelector('h1')!;
        const intro = document.querySelector('.s-title p')!.getBoundingClientRect();
        const links = document.querySelector('.s-title nav')!.getBoundingClientRect();
        const covers = document.querySelector('main')!.getBoundingClientRect();
        return { title: title.textContent, height: title.getBoundingClientRect().height, hidden: title.classList.contains('s-hidden'), introBottom: intro.bottom, linksTop: links.top, linksBottom: links.bottom, coversTop: covers.top, overflow: document.documentElement.scrollWidth > innerWidth + 1 };
      }), 'geometry');
      assert.ok(await page.getByText(intro, { exact: true }).isVisible());
      assert.ok(await page.getByRole('link', { name: 'Studio notes' }).isVisible());
      assert.ok(!geometry.overflow && geometry.linksTop >= geometry.introBottom - 1 && geometry.coversTop >= geometry.linksBottom - 1);
      assert.equal(geometry.title, 'Collection');
      if (index) assert.ok(geometry.hidden && geometry.height <= 1);
    }
  });
  assert.equal(seen.size, 5);
});
