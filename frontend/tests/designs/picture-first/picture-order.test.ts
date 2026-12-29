import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fromCms } from '../../../src/designs/picture-first/cms.ts';
import { mapSections } from '../../../src/designs/picture-first/sections.ts';
import { MappingError } from '../../../src/designs/picture-first/page-photos.ts';
import { renderSitePage } from '../../../src/designs/picture-first/site.ts';
import { countPictureSections } from '../../../src/features/pages/sections/core/pictureSections.ts';
import { readingFixture } from './content-reading-fixture.ts';
import { interleavedFixture, assertWordOrder } from './picture-order-fixture.ts';

const examples = JSON.parse(readFileSync(new URL('../fixtures/picture-section-counts.json', import.meta.url), 'utf8'));
const mapped = (data: any, page: any) => mapSections(page, fromCms(data.site, data.pages, data.media).library, data.media);

test('DES-ORD-1: cloned Mary saved order on both templates and both photo branches; four allowed, five MappingError', async () => {
  for (const template of ['content', 'contact']) {
    const { data, page, feature } = interleavedFixture(template), before = structuredClone(data);
    assert.deepEqual(mapped(data, page).story.order, [{ kind: 'text', index: 0 }, { kind: 'picture', index: 0 }, { kind: 'text', index: 1 }, { kind: 'picture', index: 1 }]);
    const result = await renderSitePage({ ...data, path: page.path });
    assert.equal(result.kind, 'page'); if (result.kind === 'page') assertWordOrder(result.html);
    assert.deepEqual(data, before);
    for (let i = 2; i < 4; i++) page.content.sections.push({ ...structuredClone(feature), id: 'extra-' + i });
    assert.equal(mapped(data, page).story.sections.length, 4);
    assert.equal((await renderSitePage({ ...data, path: page.path })).kind, 'page');
    page.content.sections.push({ ...structuredClone(feature), id: 'fifth' });
    assert.throws(() => mapped(data, page), MappingError);
  }
});

test('DES-ORD-1 DES-MAP-2: shared counting examples count parts, not media or contacts', () => {
  const { data, page, feature } = interleavedFixture();
  for (const example of examples) {
    page.content.sections = JSON.parse(JSON.stringify(example.sections).replaceAll('PHOTO', feature.content.values.photo.path));
    assert.equal(countPictureSections(page.content.sections), example.count, example.name);
    if (example.count > 4) assert.throws(() => mapped(data, page), MappingError);
    else assert.equal(mapped(data, page).story.sections.length, example.count, example.name);
  }
});

test('DES-ORD-1 DES-TPL-1: natural order on original About, split About and Selected press', async () => {
  const { data, original } = readingFixture();
  const sceneAndProse = [
    'src="/media/mary/portrait.webp"', 'src="/media/mary/chaco-sereis-no-78.webp"',
    'src="/media/mary/soft-hues-near-gallup-640.webp"', 'src="/media/mary/desert-greens-no-14.webp"',
    'Although representational', 'Artist statement',
  ];
  const tribute = 'I started representing Mary Silverwood';
  const pressLinks = ['Southwest Art, July 2008', 'Western Art Collector, June 2008'];
  for (const [dataset, path, markers] of [
    [original, '/about', [...sceneAndProse, tribute, 'Background and study', ...pressLinks]],
    [data, '/about', [...sceneAndProse, 'Background and study']],
    [data, '/about/selected-press', pressLinks],
  ] as const) {
    const before = structuredClone(dataset), page = dataset.pages.find((p: any) => p.path === path);
    assert.equal(mapped(dataset, page).story.order, undefined);
    const result = await renderSitePage({ ...dataset, path });
    assert.equal(result.kind, 'page');
    assert.ok(result.html.includes(page.title));
    const main = result.html.match(/<main\b[^>]*>([\s\S]*?)<\/main>/)?.[1];
    assert.ok(main, `Missing main content at ${path}`);
    let previous = -1;
    for (const marker of markers) {
      const at = main.indexOf(marker);
      assert.ok(at > previous, `${path}: missing or out of order: ${marker}`);
      previous = at;
    }
    if (path === '/about' && dataset === data) {
      for (const moved of [tribute, ...pressLinks]) assert.ok(!main.includes(moved), `Split About retained: ${moved}`);
    }
    assert.deepEqual(dataset, before);
  }
});
