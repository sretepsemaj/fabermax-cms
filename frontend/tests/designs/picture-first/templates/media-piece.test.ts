import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fromCms } from '../../../../src/designs/picture-first/cms.ts';
import { renderMediaPiece, pieceNeighbours, mediaPieceTemplate } from '../../../../src/designs/picture-first/templates/media/index.ts';
import { allTemplates } from '../../../../src/designs/picture-first/templates/index.ts';
import { SCREENS } from '../../../../src/designs/picture-first/screens/screens.ts';
const fixture = JSON.parse(readFileSync(new URL('../../fixtures/mary/cms.json', import.meta.url), 'utf8'));
const { site, library } = fromCms(fixture.site, fixture.pages, fixture.media);
const image = library.images.find(i => i.title === 'Chaco Series no. 74')!;
const content = { image: image.id, backLabel: 'Prints & art', backPath: '/prints' };
const url = (i: { id: string }) => '/piece/' + i.id + '?a=1&b=2';
const render = (lib: any = library, c: any = content, iu = url, pu = url, au = url) => renderMediaPiece(site, lib, c, iu, pu, au);

test('DES-PCE-1 DES-PCE-2: declaration, Mary details, escaping and validation', async () => {
  assert.equal(allTemplates.filter(t => t === mediaPieceTemplate).length, 1);
  assert.equal(allTemplates.length, 6);
  assert.deepEqual(Object.keys(mediaPieceTemplate.slots), ['image', 'backLabel', 'backPath']);
  assert.ok(Object.values(mediaPieceTemplate.slots).every(s => s.required && s.type === 'string'));
  assert.equal(mediaPieceTemplate.driver, 'scroll'); assert.equal(mediaPieceTemplate.allowsGrid, false);
  assert.deepEqual(mediaPieceTemplate.layouts, Object.fromEntries(SCREENS.map(s => [s.name, 'picture-first-media-piece'])));
  const html = await render();
  let position = html.indexOf('<h1>Chaco Series no. 74</h1>');
  for (const line of ['24&quot; X 20&quot;', 'Giclee on Paper', '$800', 'Limited Edition of 65, Unframed']) {
    const next = html.indexOf(`<p>${line}</p>`); assert.ok(next > position); position = next;
  }
  assert.match(html, /Back to Prints &amp; art/); assert.match(html, /\?a=1&amp;b=2/);
  for (const piece of [{}, { size: '', medium: ' \t', price: '\n', description: ' ' }, { size: ' <size> ', medium: ' &medium ', price: ' "price" ', description: " 'description'\n " }]) {
    const doc = await render({ ...library, images: [{ ...image, piece }] });
    assert.doesNotMatch(doc, /Ask about this piece|g-ask/);
    if (piece.size) { assert.match(doc, /<p> &lt;size&gt; <\/p>/); assert.match(doc, /<p> &amp;medium <\/p>/); assert.match(doc, /<p> &quot;price&quot; <\/p>/); assert.match(doc, /<p> &#39;description&#39;\n <\/p>/); }
    else assert.doesNotMatch(doc.slice(doc.indexOf('<h1>'), doc.indexOf('<nav>', doc.indexOf('<h1>'))), /<p>\s*<\/p>/);
  }
  for (const key of ['image', 'backLabel', 'backPath']) {
    const missing: Record<string, unknown> = { ...content }; delete missing[key];
    await assert.rejects(render(library, missing), new RegExp(`slot ${key} is missing`));
    await assert.rejects(render(library, { ...content, [key]: 42 }), new RegExp(`slot ${key} must be string`));
    await assert.rejects(render(library, { ...content, [key]: ' ' }), new RegExp(`invalid ${key}`));
  }
  for (const backPath of ['//bad', '/a/../b', '/a/./b', '/a?x', '/a#x', '/a%20b', '/a\\b', 'https://bad', '/a//b']) await assert.rejects(render(library, { ...content, backPath }), /invalid backPath/);
  for (const backPath of ['/', '/a-b_1/~part.x/', '/gallery']) assert.ok(await render(library, { ...content, backPath }));
  for (const patch of [{ title: '' }, { alt: ' ' }, { width: 0 }, { width: 1.5 }, { height: -1 }, { piece: null }, { piece: [] }]) await assert.rejects(render({ ...library, images: [{ ...image, ...patch }] }), /invalid image/);
  await assert.rejects(render(library, content, () => ' '), /imageUrl/);
  assert.equal(await render(library, content, url, url, () => { throw Error('obsolete callback'); }), html);
  assert.equal(await renderMediaPiece(site, library, content, url, url, undefined), html);
});

test('DES-PCE-2: original neighbours skip other categories and absent pieces without wrapping', async () => {
  const a = { ...image, id: 'a' }, b = { ...image, id: 'b' }, c = { ...image, id: 'c' };
  const solo = { ...image, id: 'solo', category: 'solo' }, absent = { ...image, id: 'absent', piece: undefined };
  const lib = { ...library, images: [a, solo, absent, b, c] };
  for (const [selected, previous, next] of [[a, undefined, b], [b, a, c], [c, b, undefined], [solo, undefined, undefined]]) {
    const neighbours = pieceNeighbours(lib, selected!.id);
    assert.equal(neighbours.previous, previous); assert.equal(neighbours.next, next);
    const html = await render(lib, { ...content, image: selected!.id });
    assert.equal(html.includes('← Previous'), !!previous); assert.equal(html.includes('Next →'), !!next);
  }
  for (const [id, error] of [['missing', /Media: unknown image missing/], ['absent', /Media: invalid image absent\.piece/]] as const) {
    assert.throws(() => pieceNeighbours(lib, id), error);
    await assert.rejects(render(lib, { ...content, image: id }), error);
  }
  await assert.rejects(render(lib, { ...content, image: 'b' }, url, () => ''), /pieceUrl/);
});
