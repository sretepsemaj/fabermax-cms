import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import * as pw from 'playwright';
import { TESTED_SIZES } from '../../../src/designs/picture-first/screens/screens.ts';
import { astro, bounded, start } from '../../support/picture-first-copies.mjs';

const mary = new URL('../fixtures/mary/cms-live.json', import.meta.url);
const choices = [{ words_align: 'left' }, { words_align: 'center' }, { words_size: 'normal' },
  { words_size: 'larger' }, { words_size: 'smaller' }, { words_color: '#234567' },
  { words_align: 'center', words_size: 'larger', words_color: '#234567' }];
const image = '<svg xmlns="http://www.w3.org/2000/svg" width="80" height="120"/>';

test('DES-CRD-4: only the selected scene changes its responsive words on content and contact', { timeout: 150000 }, async () => {
  const data = JSON.parse(readFileSync(mary, 'utf8'));
  const { site, pages, media } = data;
  site.identity.page_design = 'picture_first';
  site.theme = { ...site.theme, fonts: {}, colors: { palette: { background: '#eeeeee', accent: '#cc2200' } } };
  const cmsPage = pages.find(p => p.path === '/about');
  const photo = { source: 'path', path: media.find(m => m.media_type === 'image').file_path, alt: 'Artwork' };
  const values = { photo, title: 'Artwork', eyebrow: 'Studio', story: '2020 A [painting](/work).\n\nIn the studio.', action: { label: 'More work', href: '/work' } };
  const sections = ['first', 'second'].map(id => ({ id, type: 'slot_section', layout: 'slot_section.feature_split', settings: {}, content: { values } }));
  cmsPage.content = { schema: 'page.sections.v1', picture_split: 'half', sections };
  const h = await start(false), browser = await (pw.chromium ?? pw.default.chromium).launch({ timeout: 10000 });
  try {
    Object.assign(h.state, { pages, media });
    const { drawPictureFirstExport } = await h.load('src/features/export/pictureFirst.ts');
    async function draw() {
      let visitor;
      for (const url of [cmsPage.path, `/admin/preview/${cmsPage.id}`]) {
        const ctx = astro(h.state.host, url);
        const response = await h.respond(ctx, site, cmsPage.path);
        assert.equal(response.status, 200);
        const html = await response.text();
        const exp = await drawPictureFirstExport({ ...data, footer: { show_site_name: true } }, cmsPage.path, ctx.url.href);
        assert.equal(exp.html, html);
        if (url === cmsPage.path) visitor = html;
      }
      return visitor;
    }
    const page = await bounded(browser.newPage());
    await page.route('**/*', route => route.request().resourceType() === 'image'
      ? route.fulfill({ contentType: 'image/svg+xml', body: image }) : route.fulfill({ status: 404, body: '' }));
    async function measure(html) {
      await page.setContent(html, { timeout: 5000 });
      return page.evaluate(() => {
        if (document.documentElement.scrollWidth > innerWidth) throw Error('Sideways scroll');
        return [...document.querySelectorAll('.c-track')].map(track =>
          ['.g-eyebrow', 'h2', '.c-body p', '.c-year-rest', '.c-body a', '.g-ask a'].map(selector => {
            const style = getComputedStyle(track.querySelector(selector));
            return { color: style.color, align: style.textAlign, size: parseFloat(style.fontSize) };
          }));
      });
    }
    for (const template of ['content', 'contact']) for (const look of ['own', 'picture_first']) {
      site.identity.look = look;
      cmsPage.template = template;
      sections.forEach(s => { s.settings = {}; });
      const base = await draw();
      site.theme.story_words_colors = ['#abcdef'];
      assert.equal(await draw(), base);
      delete site.theme.story_words_colors;
      const docs = [];
      for (const choice of choices) for (const selected of [0, 1]) {
        sections[selected].settings = choice;
        docs.push({ selected, choice, html: await draw() });
        sections[selected].settings = {};
      }
      for (const { width, height } of TESTED_SIZES) for (const reducedMotion of ['reduce', 'no-preference']) {
        await page.setViewportSize({ width, height });
        await page.emulateMedia({ reducedMotion });
        const normal = await measure(base);
        assert.equal(normal.length, 2);
        for (const { html, choice, selected } of docs) {
          const tracks = await measure(html);
          assert.deepEqual(tracks[1-selected], normal[1-selected]);
          for (const [i, actual] of tracks[selected].entries()) {
            const before = normal[selected][i];
            assert.equal(actual.align, choice.words_align ?? before.align);
            assert.equal(actual.color, choice.words_color ? 'rgb(35, 69, 103)' : before.color);
            const scale = ({ smaller: 0.875, larger: 1.2 })[choice.words_size] ?? 1;
            assert.ok(Math.abs(actual.size - scale * before.size) < .02, `${template}/${look} at ${width}: ${JSON.stringify(choice)} element ${i}`);
          }
        }
      }
    }
  } finally { await bounded(browser.close()); await h.close(); }
});
