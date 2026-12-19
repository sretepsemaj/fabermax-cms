import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import { astro, root, start } from '../../support/picture-first-copies.mjs';

const json = file => JSON.parse(readFileSync(file, 'utf8'));
const mary = json(resolve(root, 'tests/designs/fixtures/mary/cms-live.json'));
const frozen = resolve(root, 'tests/fixtures/fmcms49-base');
const { sources } = json(resolve(frozen, 'provenance.json'));
const replacements = new Map(Object.entries(sources).map(([file, source]) => [resolve(root, '..', source), resolve(frozen, file)]));
const baseSource = { name: 'pre-edit-story', enforce: 'pre', load(id) {
  if (replacements.has(id)) return readFileSync(replacements.get(id), 'utf8');
} };

// Use the actual visitor and Preview adapter, and match each request's canonical in the export.
async function documents(base) {
  const h = await start(false, false, base ? [baseSource] : []);
  try {
    const data = structuredClone(mary);
    data.site.identity.page_design = 'picture_first';
    h.state.pages = data.pages; h.state.media = data.media;
    const { drawPictureFirstExport } = await h.load('src/features/export/pictureFirst.ts');
    const docs = new Map();
    async function draw(page, key) {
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
      docs.set(key, result);
    }
    for (const page of data.pages.filter(p => p.published)) await draw(page, page.path);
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
        const key = `${template}/${split}/${between.length}`;
        await draw(page, key);
        if (!base) {
          page.content.sections.at(-1).settings = { picture_size: 'larger', picture_side: 'left' };
          await draw(page, key + ':choice');
          for (const [i, html] of docs.get(key + ':choice').entries()) {
            assert.notEqual(html, docs.get(key)[i]);
            const tracks = [...html.matchAll(/<section class="(g-track c-track[^"<>]*)"/g)].map(m => m[1]);
            assert.deepEqual(tracks, ['g-track c-track', 'g-track c-track c-size-larger c-left']);
          }
          docs.delete(key + ':choice');
        }
      }
    }
    return docs;
  } finally { await h.close(); }
}

test('DES-CRD-2: complete no-choice documents match pre-edit Mary and both sections templates', { timeout: 60000 }, async () => {
  const base = await documents(true);
  assert.deepEqual(await documents(false), base);
});
