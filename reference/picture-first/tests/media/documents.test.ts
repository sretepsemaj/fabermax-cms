import assert from 'node:assert/strict';
import { test } from 'node:test';
import { mkdtemp, mkdir, writeFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { parseLibrary, loadLibrary, libraryDocument, libraryImage, softImages } from '../../src/media/library.ts';

const doc = () => ({ id: 'press', original: 'a'.repeat(64) + '.pdf', title: 'Article' });
const fresh = () => ({ schema: 'fabermax_library/1', site: 'sample', images: [], documents: [doc()] });
const parse = (v: unknown) => parseLibrary('sample', JSON.stringify(v));
function paths(v: unknown) {
  const r = parse(v); assert.ok(!r.ok);
  return r.problems.map(p => p.split(':')[0]);
}
test('MED-DOC-1 ordered frozen detached documents, legacy shapes and lookups', async () => {
  const input = fresh();
  input.documents.push({ ...doc(), id: 'second', original: 'b'.repeat(64) + '.pdf' });
  const r = parse(input); const again = parse(input); assert.ok(r.ok && again.ok);
  assert.deepEqual(r.library.documents, input.documents);
  for (const v of [r.library, r.library.documents, ...r.library.documents!]) assert.ok(Object.isFrozen(v));
  assert.notEqual(r.library.documents![0], again.library.documents![0]);
  assert.notEqual(r.library.documents![0], input.documents[0]);
  input.documents[0].title = 'Changed';
  assert.equal(libraryDocument(r.library, 'press'), r.library.documents![0]);
  assert.equal(r.library.documents![0].title, 'Article');
  assert.equal(libraryDocument(r.library, 'missing'), undefined);
  assert.equal(libraryImage(r.library, 'press'), undefined);
  assert.deepEqual(softImages(r.library), []);
  const empty = parse({ ...fresh(), documents: [] }); assert.ok(empty.ok);
  assert.deepEqual(empty.library.documents, []); assert.ok(Object.isFrozen(empty.library.documents));
  const legacy = parse({ schema: 'fabermax_library/1', site: 'sample', images: [] }); assert.ok(legacy.ok);
  assert.deepEqual(legacy.library, { site: 'sample', images: [] });
  assert.equal(libraryDocument(legacy.library, 'press'), undefined);
  const root = await mkdtemp(join(tmpdir(), 'documents-'));
  try {
    await mkdir(join(root, 'sites/sample'), { recursive: true });
    await writeFile(join(root, 'sites/sample/library.json'), JSON.stringify(input));
    assert.deepEqual(await loadLibrary(root, 'sample'), parse(input));
  } finally { await rm(root, { recursive: true, force: true }); }
});
test('MED-DOC-1 malformed containers, fields, filenames and aggregate conflicts', () => {
  for (const bad of [null, {}, '', 1, false]) assert.deepEqual(paths({ ...fresh(), documents: bad }), ['documents']);
  for (const bad of [null, [], '', 1, false]) assert.deepEqual(paths({ ...fresh(), documents: [bad] }), ['documents[0]']);
  const cases = {
    id: [undefined, null, '', 'Upper', 'a--b', '../x', 1],
    title: [undefined, null, '', '  ', 1, [], {}],
    original: [undefined, null, 1, '', 'abc.pdf', 'A'.repeat(64) + '.pdf', '../' + doc().original, 'x/' + doc().original, 'x\\' + doc().original, doc().original + '?x', doc().original + '#x', doc().original + ' ', 'a'.repeat(64) + '.PDF'],
    extra: [true],
  };
  for (const [field, values] of Object.entries(cases)) for (const bad of values) {
    assert.deepEqual(paths({ ...fresh(), documents: [{ ...doc(), [field]: bad }] }), [`documents[0].${field}`]);
  }
  for (const end of ['\n', '\r', '\r\n', '\u2028', '\u2029']) for (const field of ['id', 'original'] as const)
    assert.deepEqual(paths({ ...fresh(), documents: [{ ...doc(), [field]: doc()[field] + end }] }), [`documents[0].${field}`]);
  assert.deepEqual(paths({ ...fresh(), documents: [doc(), doc()] }), ['documents[1].id', 'documents[1].original']);
  const image = { id: 'press', original: 'b'.repeat(64) + '.jpg', width: 100, height: 100, title: 'Work', category: 'art', alt: 'Work', piece: { medium: 'Ink' } };
  assert.deepEqual(paths({ ...fresh(), images: [image], documents: [{ ...doc(), title: '' }] }), ['documents[0].title', 'documents[0].id']);
  const r = parse({ ...fresh(), images: [image], documents: [{ ...doc(), id: 'article' }] }); assert.ok(r.ok);
  assert.equal(libraryDocument(r.library, 'press'), undefined);
  assert.equal(libraryImage(r.library, 'press'), r.library.images[0]);
  assert.deepEqual(softImages(r.library), [{ id: 'press', longSide: 100 }]);
});
