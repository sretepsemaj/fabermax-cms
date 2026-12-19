import test from 'node:test';
import assert from 'node:assert/strict';
import * as pw from 'playwright';
import { TESTED_SIZES } from '../../../src/designs/picture-first/screens/screens.ts';
import { renderContentStory } from '../../../src/designs/picture-first/templates/content/story.ts';
import { imageUrl, library, site } from './templates/fixture.ts';
import { bounded } from '../../support/picture-first-copies.mjs';

const chromium = pw.chromium ?? pw.default?.chromium;

test('DES-CRD-3: story sizes and sides on odd/even tracks, with and without a page split', { timeout: 90000 }, async () => {
  const portraits = { ...library, images: library.images.slice(0, 2).map(im => ({ ...im, width: 400, height: 1200 })) };
  const story = { title: 'Paintings', sections: portraits.images.map((im, i) => ({
    number: i + 1, image: im.id, body: i ? 'Short.' : 'A longer caption. '.repeat(24),
  })) };
  const draw = settings => renderContentStory(site, portraits, { ...story, ...settings }, imageUrl, d => d.original);
  const defaults = await draw({}), half = await draw({ picture_split: 'half' });
  assert.equal(await draw({ picture_split: 'picture_larger' }), defaults);
  assert.notEqual(half, defaults);
  const documents = new Map([['/default', defaults], ['/half', half]]);
  const cases = [];
  for (const size of [undefined, 'half', 'larger']) for (const side of [undefined, 'left', 'right']) {
    const path = `/choice-${cases.length}`;
    const sections = story.sections.map(s => ({ ...s, picture_size: size, picture_side: side }));
    documents.set(path, await draw({ sections }));
    cases.push({ size, side, path });
  }
  const mixed = [ { ...story.sections[0], picture_size: 'larger', picture_side: 'right' }, story.sections[1] ];
  documents.set('/neighbor', await draw({ sections: mixed }));
  documents.set('/legacy', await draw({ sections: mixed, picture_split: 'half' }));
  documents.set('/legacy-sides', await draw({ picture_split: 'half', sections: story.sections.map((s, i) =>
    ({ ...s, picture_side: i ? 'left' : 'right' })) }));
  const images = new Map(portraits.images.map(im => [imageUrl(im), `<svg xmlns="http://www.w3.org/2000/svg" width="${im.width}" height="${im.height}"/>`]));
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
            const image = stage.querySelector('img');
            return { stage: stage.getBoundingClientRect().toJSON(), photo: box('.g-photo'), words: box('.g-words'),
              image: box('img'), cap: parseFloat(getComputedStyle(image).maxHeight), fit: getComputedStyle(image).objectFit,
              loaded: image.naturalWidth > 0, overflow: document.documentElement.scrollWidth > innerWidth };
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
        for (const { size, side, path } of cases) {
          for (const [i, scene] of (await measure(path)).entries()) {
            assert.ok(scene.loaded && !scene.overflow);
            assert.equal(scene.fit, 'contain');
            if (width <= height || height <= 500) { assert.deepEqual(scene, normal[i]); continue; }
            assert.equal(scene.photo.left < scene.words.left, side ? side === 'left' : i === 0);
            if (size === 'half') assert.ok(Math.abs(scene.photo.width - scene.words.width) <= .02 * scene.photo.width);
            if (size === 'larger') {
              assert.ok(scene.photo.width >= 1.499 * scene.words.width);
              assert.ok(scene.image.height >= 1.1 * normal[i].image.height);
              assert.ok(Math.abs(scene.cap - .9 * height) < 1);
            }
          }
        }
        const neighbor = await measure('/neighbor'), legacy = await measure('/legacy');
        assert.deepEqual(neighbor[1], normal[1]);
        assert.deepEqual(legacy[1], split[1]);
        assert.deepEqual(legacy[0], neighbor[0]);
        for (const [i, scene] of (await measure('/legacy-sides')).entries()) {
          if (width <= height || height <= 500) assert.deepEqual(scene, normal[i]);
          else {
            assert.equal(scene.photo.left < scene.words.left, i === 1);
            assert.ok(Math.abs(scene.photo.width - scene.words.width) <= .02 * scene.photo.width);
            assert.equal(scene.image.height, split[i].image.height);
          }
        }
      } finally { await bounded(context.close()); }
    }
  } finally { await bounded(browser.close()); }
});
