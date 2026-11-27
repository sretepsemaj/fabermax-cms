import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fromCms } from '../../../src/designs/picture-first/cms.ts';
import { renderMediaCategory } from '../../../src/designs/picture-first/templates/media/index.ts';
const fixture = JSON.parse(readFileSync(new URL('../fixtures/mary/cms.json', import.meta.url), 'utf8'));
test('DES-CMS-3: description preserved exactly or omitted, with unchanged category HTML', async () => {
  const original = JSON.stringify(fixture);
  const baseline = fromCms(fixture.site, fixture.pages, fixture.media);
  const chaco = baseline.library.images.find(i => i.title === 'Chaco Series no. 74')!;
  assert.deepEqual(chaco.piece, { size: '24" X 20"', medium: 'Giclee on Paper', price: '$800', description: 'Limited Edition of 65, Unframed' });
  const content = { title: 'Gallery', category: chaco.category }, url = () => '/local';
  const html = await renderMediaCategory(baseline.site, baseline.library, content, url, url);
  assert.doesNotMatch(html, /Limited Edition/);
  for (const description of [undefined, null, '', ' \t\n', 42, '  Artist & <line> "quoted"\nexact  ']) {
    const input = structuredClone(fixture);
    input.media.find((i: { id: number }) => String(i.id) === chaco.id).description = description;
    const before = JSON.stringify(input);
    const result = fromCms(input.site, input.pages, input.media);
    const piece = result.library.images.find(i => i.id === chaco.id)!.piece!;
    if (typeof description === 'string' && description.trim()) assert.equal(piece.description, description);
    else assert.equal(Object.hasOwn(piece, 'description'), false);
    assert.equal(JSON.stringify(input), before);
    assert.equal(await renderMediaCategory(result.site, result.library, content, url, url), html);
  }
  assert.equal(JSON.stringify(fixture), original);
});
