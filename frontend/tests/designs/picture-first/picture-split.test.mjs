import test from 'node:test';
import assert from 'node:assert/strict';
import * as pw from 'playwright';
import { TESTED_SIZES } from '../../../src/designs/picture-first/screens/screens.ts';
import { renderContentStory } from '../../../src/designs/picture-first/templates/content/story.ts';
import { imageUrl, library, site } from './templates/fixture.ts';
import { bounded } from '../../support/picture-first-copies.mjs';

const chromium = pw.chromium ?? pw.default?.chromium;

test('DES-CNT-3: odd and even picture boxes share tall wide screens only', { timeout: 60000 }, async () => {
  const story = { title: 'Paintings', sections: library.images.slice(0, 2).map((im, i) => ({
    number: i + 1, image: im.id, body: i ? 'Short.' : 'A longer caption. '.repeat(24),
  })) };
  const draw = settings => renderContentStory(site, library, { ...story, ...settings }, imageUrl, d => d.original);
  const defaults = await draw({}), half = await draw({ picture_split: 'half' });
  assert.equal(await draw({ picture_split: 'picture_larger' }), defaults);
  assert.notEqual(half, defaults);
  const documents = new Map([['/default', defaults], ['/half', half]]);
  const images = new Map(library.images.map(im => [imageUrl(im), `<svg xmlns="http://www.w3.org/2000/svg" width="${im.width}" height="${im.height}"/>`]));
  const browser = await chromium.launch({ timeout: 10000 });
  try {
    for (const { width, height } of TESTED_SIZES) for (const reducedMotion of ['reduce', 'no-preference']) {
      const context = await bounded(browser.newContext({ viewport: { width, height }, reducedMotion }));
      try {
        await bounded(context.route('**/*', route => {
          const url = new URL(route.request().url());
          if (url.origin === 'https://fixture.test') {
            if (documents.has(url.pathname)) return route.fulfill({ contentType: 'text/html', body: documents.get(url.pathname) });
            if (images.has(url.pathname)) return route.fulfill({ contentType: 'image/svg+xml', body: images.get(url.pathname) });
          }
          return route.fulfill({ status: 404, body: '' });
        }));
        const page = await bounded(context.newPage());
        const measure = async path => {
          await page.goto('https://fixture.test' + path, { timeout: 10000 });
          return bounded(page.evaluate(() => [...document.querySelectorAll('.c-track .g-stage')].map(stage => {
            const box = selector => stage.querySelector(selector).getBoundingClientRect().toJSON();
            return { photo: box('.g-photo'), words: box('.g-words'), loaded: stage.querySelector('img').naturalWidth > 0 };
          })));
        };
        const normal = await measure('/default'), split = await measure('/half');
        assert.equal(split.length, 2);
        for (const [i, { photo, words, loaded }] of split.entries()) {
          assert.ok(loaded && photo.width > 0 && words.width > 0);
          if (width > height && height > 500) {
            assert.ok(Math.abs(photo.width - words.width) <= .02 * photo.width);
            assert.equal(photo.left < words.left, i === 0);
          } else assert.deepEqual(split[i], normal[i]);
        }
      } finally { await bounded(context.close()); }
    }
  } finally { await bounded(browser.close()); }
});
