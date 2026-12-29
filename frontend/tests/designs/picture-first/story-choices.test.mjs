import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { astro, root, start } from '../../support/picture-first-copies.mjs';

const json = file => JSON.parse(readFileSync(file, 'utf8'));
const mary = json(resolve(root, 'tests/designs/fixtures/mary/cms-live.json'));

// Use the actual visitor and Preview adapter, and match each request's canonical in the export.
test('DES-CRD-2: independent story choices on both templates in visitor, preview and export', {timeout:60000}, async () => {
  const h = await start(false);
  try {
    const data = structuredClone(mary);
    data.site.identity.page_design = 'picture_first';
    h.state.pages = data.pages; h.state.media = data.media;
    const { drawPictureFirstExport } = await h.load('src/features/export/pictureFirst.ts');
    async function draw(page) {
      const stored = structuredClone(page.content);
      const result = [];
      for (const url of [page.path, `/admin/preview/${page.id}`]) {
        const ctx = astro(h.state.host, url);
        const response = await h.respond(ctx, data.site, page.path);
        assert.equal(response.status, 200);
        const html = await response.text();
        const out = await drawPictureFirstExport({ ...data, footer: { show_site_name: true } }, page.path, ctx.url.href);
        assert.equal(out.status, 200); assert.equal(out.html, html);
        result.push(html);
      }
      assert.deepEqual(page.content, stored);
      return result;
    }
    for (const page of data.pages.filter(p => p.published)) await draw(page);
    const page = data.pages.find(p => p.path === '/about');
    const path = data.media.find(m => m.media_type === 'image').file_path;
    const story = id => ({ id, type: 'slot_section', layout: 'slot_section.feature_split', content: { values: {
      photo: { source: 'path', path, alt: 'Painting' }, story: 'A few words.', title: id,
    } } });
    const text = { id: 'text', type: 'slot_section', layout: 'slot_section.text', content: { values: { body: 'Interlude' } } };
    for (const template of ['content', 'contact']) for (const split of [undefined, 'half', 'picture_larger']) {
      for (const between of [[], [text]]) {
        page.template = template;
        page.content = { schema: 'page.sections.v1', ...(split ? { picture_split: split } : {}),
          sections: [story('first'), ...between, story('second')] };
        for (const html of await draw(page)) assert.equal((html.match(/<section class="g-track c-track"/g) ?? []).length, 2);
        page.content.sections.at(-1).settings = { picture_size: 'larger', picture_side: 'left' };
        for (const html of await draw(page)) {
          const tracks = [...html.matchAll(/<section class="(g-track c-track[^"<>]*)"/g)].map(m => m[1]);
          assert.deepEqual(tracks, ['g-track c-track', 'g-track c-track c-size-larger c-left']);
        }
      }
    }
  } finally { await h.close(); }
});
