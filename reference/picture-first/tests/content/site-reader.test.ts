import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtemp, mkdir, readFile, writeFile, rm, symlink, rename } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { loadSite, checkSite } from '../../src/content/site-reader.ts';
import { defineTemplate } from '../../src/templates/template-contract.ts';

const templates = [['Home', null], ['Media', 'index'], ['Media', 'category'], ['Content', 'story'], ['Content', 'contact']].map(([name, view]) => defineTemplate({ name, view, slots: { title: { type: 'string', required: true } }, layouts: { phone: 'p', tablet: 't', sideways: 's', laptop: 'l' }, driver: 'scroll', allowsGrid: false }));
async function fixture(run: (c: any) => Promise<void>) {
  const root = await mkdtemp(join(tmpdir(), 'content-test-'));
  const dir = join(root, 'sites/sample');
  const data = JSON.parse(await readFile(new URL('./fixture.json', import.meta.url), 'utf8'));
  const put = (name: string, value: unknown) => writeFile(join(dir, name), JSON.stringify(value));
  const pages = templates.map((t, i) => ({ template: t.name, view: t.view, path: `/p${i}`, content: { ...data.content } }));
  try {
    await mkdir(join(dir, 'pages'), { recursive: true });
    await put('site.json', data.site); await put('library.json', data.library);
    for (let i = 0; i < pages.length; i++) await put(`pages/${i}.json`, pages[i]);
    await run({ root, dir, data, pages, put });
  } finally { await rm(root, { recursive: true, force: true }); }
}
const fields = (r: Awaited<ReturnType<typeof checkSite>>) => {
  assert.equal(r.ok, false);
  if (r.ok) throw Error('unexpected success');
  assert.deepEqual(Object.keys(r).sort(), ['ok', 'problems']);
  for (const p of r.problems) { assert.ok(p.file.includes('sites')); assert.ok(p.message.trim()); }
  return r.problems.map(p => p.field);
};
test('CNT-SRC-1 three/four links, all five supplied pairs and filename order', async () => fixture(async c => {
  assert.equal((await checkSite(c.root, 'sample', templates)).ok, true);
  c.data.site.nav.push({ label: 'Extra', path: '/extra' }); await c.put('site.json', c.data.site);
  delete c.pages[0].view; await c.put('pages/0.json', c.pages[0]);
  await writeFile(join(c.dir, 'pages/ignored.txt'), '{');
  const r = await loadSite(c.root, 'sample', templates);
  assert.equal(r.ok, true); if (r.ok) { assert.equal(r.pages.length, 5); assert.equal(r.pages[0].view, null); }
  assert.ok(fields(await loadSite(c.root, 'sample', templates.slice(1))).includes('template'));
  assert.ok(fields(await loadSite(c.root, 'sample', templates.slice(0, 4))).includes('view'));
}));
test('CNT-SRC-1 malformed sources, fields, duplicate and unsafe paths', async () => fixture(async c => {
  for (const path of ['relative', '//host', '/a/../b', '/a%20b', '/a?b', '/a\\b', '/a//b']) {
    c.pages[0].path = path; await c.put('pages/0.json', c.pages[0]);
    assert.ok(fields(await loadSite(c.root, 'sample', templates)).includes('path'));
  }
  c.pages[0].path = '/p1'; await c.put('pages/0.json', c.pages[0]);
  assert.equal(fields(await loadSite(c.root, 'sample', templates)).filter(f => f === 'path').length, 2);
  c.data.site.name = ''; await c.put('site.json', c.data.site);
  assert.ok(fields(await loadSite(c.root, 'sample', templates)).includes('name'));
  for (const source of ['site.json', 'library.json', 'pages/0.json']) {
    await writeFile(join(c.dir, source), '{');
    assert.ok(fields(await loadSite(c.root, 'sample', templates)).includes('$'));
    await rm(join(c.dir, source));
  }
}));
test('CNT-CHK-1 aggregates every-page slots and nested repeated references', async () => fixture(async c => {
  for (let i = 0; i < 5; i++) {
    c.pages[i].content = { sections: [{ image: 'missing', piece: 'missing' }, { images: ['missing'], featuredPieces: [null] }], pieces: 'wrong' };
    await c.put(`pages/${i}.json`, c.pages[i]);
  }
  assert.equal((await loadSite(c.root, 'sample', templates)).ok, true);
  const f = fields(await checkSite(c.root, 'sample', templates));
  for (const field of ['content.title', 'content.sections[0].image', 'content.sections[0].piece', 'content.sections[1].images[0]', 'content.sections[1].featuredPieces[0]', 'content.pieces']) assert.equal(f.filter(x => x === field).length, 5);
}));
test('MED-DOC-1 pass-through, library diagnostics and image-only references', async () => fixture(async c => {
  c.data.library.documents = [{ id: 'press', original: 'c'.repeat(64) + '.pdf', title: 'Article' }];
  for (const image of c.data.library.images) if (image.piece) { delete image.piece.size; delete image.piece.price; }
  await c.put('library.json', c.data.library);
  for (const reader of [loadSite, checkSite]) {
    const r = await reader(c.root, 'sample', templates); assert.ok(r.ok);
    assert.deepEqual(r.library.documents, c.data.library.documents);
    assert.deepEqual(r.library.images, c.data.library.images);
  }
  for (const key of ['image', 'piece']) {
    c.pages[0].content[key] = 'press'; await c.put('pages/0.json', c.pages[0]);
    assert.ok(fields(await checkSite(c.root, 'sample', templates)).includes(`content.${key}`));
    delete c.pages[0].content[key];
  }
  await c.put('pages/0.json', c.pages[0]);
  c.data.library.documents[0].title = '';
  await c.put('library.json', c.data.library);
  for (const reader of [loadSite, checkSite]) {
    const r = await reader(c.root, 'sample', templates); assert.ok(!r.ok);
    assert.ok(r.problems.some(p => p.file === join(c.dir, 'library.json') && p.field === 'documents[0].title'));
  }
}));
for (const entry of ['site.json', 'library.json', 'pages/0.json', 'pages', '.', '..']) {
  test(`CNT-SRC-1 rejects symlink boundary ${entry}`, async () => fixture(async c => {
    const source = join(c.dir, entry); const outside = join(c.root, 'outside');
    await rename(source, outside); await symlink(outside, source);
    assert.ok(fields(await checkSite(c.root, 'sample', templates)).includes('$'));
  }));
}
