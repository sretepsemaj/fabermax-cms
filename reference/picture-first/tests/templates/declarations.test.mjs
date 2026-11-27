import assert from 'node:assert/strict';
import { readFile, mkdtemp, mkdir, writeFile, rm } from 'node:fs/promises';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
const load = p => import(new URL('../../' + p, import.meta.url).href);

/** @clause TPL-MED-2, TPL-MED-3, TPL-CNT-1, TPL-CNT-2, TPL-CNT-3 */
test('actual declarations, shallow content checks and temporary site diagnostics', async () => {
const api = await load('src/templates/index.ts');
const media = await load('src/templates/media/index.ts');
const content = await load('src/templates/content/index.ts');
const { homeTemplate } = await load('src/templates/home/index.ts');
const { defineTemplate, checkContent } = await load('src/templates/template-contract.ts');
const { checkSite } = await load('src/content/site-reader.ts');
const { SCREENS } = await load('src/screens/screens.ts');
const required = type => ({ type, required: true });
const optional = type => ({ type, required: false });
const expected = [
  ['Home', null, homeTemplate, 'picture-first-home', { featuredPieces: required('array'), homeLinkLabel: required('string'), homeLinkPath: required('string') }],
  ['Media', 'index', media.mediaIndexTemplate, 'picture-first-media-index', { title: required('string'), categories: required('array') }],
  ['Media', 'category', media.mediaCategoryTemplate, 'picture-first-media-category', { title: required('string'), intro: optional('string'), category: required('string') }],
  ['Content', 'story', content.contentStoryTemplate, 'picture-first-content-story', { title: required('string'), intro: optional('string'), sections: required('array'), textSections: optional('array') }],
  ['Content', 'contact', content.contentContactTemplate, 'picture-first-content-contact', { title: required('string'), intro: optional('string'), image: required('string'), details: required('array'), emailLink: required('string') }],
];
assert.ok(Array.isArray(api.allTemplates), 'allTemplates must be an array');
assert.equal(api.allTemplates.length, 5);
assert.equal(new Set(api.allTemplates).size, 5);
for (const [i, [name, view, declaration, layout, slots]] of expected.entries()) {
  assert.ok(declaration, `${name}/${view} export missing`);
  assert.equal(api.allTemplates[i], declaration, 'registry must reuse original objects');
  assert.equal(defineTemplate(declaration), declaration);
  assert.equal(declaration.name, name);
  assert.equal(declaration.view, view);
  assert.deepEqual(declaration.slots, slots);
  assert.equal(declaration.driver, i === 0 ? 'clock' : 'scroll');
  assert.equal(declaration.allowsGrid, i === 1);
  assert.deepEqual(declaration.layouts, Object.fromEntries(SCREENS.map(s => [s.name, layout])));
}
for (const [key, value] of Object.entries({ homeTemplate, mediaIndexTemplate: media.mediaIndexTemplate, mediaCategoryTemplate: media.mediaCategoryTemplate, contentStoryTemplate: content.contentStoryTemplate, contentContactTemplate: content.contentContactTemplate })) assert.equal(api[key], value);
for (const file of ['src/templates/media/index.ts', 'src/templates/content/index.ts']) {
  const source = await readFile(new URL('../../' + file, import.meta.url), 'utf8');
  assert.match(source, /import[\s\S]*?defineTemplate[\s\S]*?from\s*['"]\.\.\/template-contract\.ts['"]/);
  assert.ok((source.match(/defineTemplate\s*\(/g) || []).length >= 2, `${file}: construct both declarations using defineTemplate`);
}
const links = [{ label: 'Contact', path: '/contact' }, { label: 'Email', address: 'mailto:artist@example.test' }, { label: 'Press', document: 'press-one' }];
const sections = Array.from({ length: 4 }, (_, i) => ({ ...(i % 2 ? { eyebrow: 'Working' } : { number: i + 1 }), heading: `Section ${i + 1}`, body: 'A brief account of the work.', image: 'art', ...(i < 3 ? { link: links[i] } : {}) }));
const good = [
  { featuredPieces: ['art', 'art', 'art'], homeLinkLabel: 'Work', homeLinkPath: '/work' },
  { title: 'Work', categories: [{ name: 'Paintings', path: '/work/paintings', image: 'art' }] },
  { title: 'Paintings', intro: 'Recent work', category: 'paintings' },
  { title: 'About', intro: 'The artist', sections: sections.slice(0, 3), textSections: [
    { kind: 'text', body: 'Long plain text. '.repeat(80) },
    { kind: 'text', heading: 'Exhibitions', body: 'Exhibition history' },
    { kind: 'questions', questions: [{ question: 'Where?', answer: 'In the studio.' }] },
    { kind: 'links', title: 'Press', intro: 'Read more', links },
    { kind: 'links', title: 'More', links: [links[0]] },
  ] },
  { title: 'Contact', intro: 'Get in touch', image: 'art', details: [{ label: 'Studio', text: 'By appointment' }], emailLink: 'mailto:artist@example.test' },
];
const wrong = type => type === 'string' ? [] : {};
for (let i = 0; i < expected.length; i++) {
  const declaration = api.allTemplates[i];
  const before = structuredClone(good[i]);
  assert.deepEqual(checkContent(declaration, good[i]), []);
  const minimal = structuredClone(good[i]);
  for (const [slot, descriptor] of Object.entries(declaration.slots)) {
    const missing = structuredClone(good[i]); delete missing[slot];
    const issues = checkContent(declaration, missing);
    if (descriptor.required) assert.ok(issues.some(d => d.slot === slot && d.kind === 'missing'));
    else { assert.deepEqual(issues, []); delete minimal[slot]; }
    assert.ok(checkContent(declaration, { ...good[i], [slot]: wrong(descriptor.type) }).some(d => d.slot === slot && d.kind === 'type'));
    assert.ok(checkContent(declaration, { ...good[i], [slot]: null }).some(d => d.slot === slot && d.kind === 'type'));
  }
  assert.deepEqual(checkContent(declaration, minimal), []);
  assert.deepEqual(good[i], before);
}
assert.deepEqual(checkContent(content.contentStoryTemplate, { title: 'Four', sections }), []);
const root = await mkdtemp(join(tmpdir(), 'cms18-acceptance-'));
const dir = join(root, 'sites', 'sample');
const put = (file, data) => writeFile(join(dir, file), JSON.stringify(data));
const pages = expected.map(([template, view], i) => ({ template, view, path: ['/','/work','/work/paintings','/about','/contact'][i], content: structuredClone(good[i]) }));
const check = () => checkSite(root, 'sample', api.allTemplates);
function hasProblem(result, i, field) {
  assert.equal(result.ok, false, `Expected failure for page ${i} ${field}`);
  assert.ok(result.problems.some(p => p.file === join(dir, 'pages', `${i}.json`) && p.field === field && p.message.trim()), JSON.stringify(result));
}
async function changed(i, page, field) {
  await put(`pages/${i}.json`, page);
  try { hasProblem(await check(), i, field); }
  finally { await put(`pages/${i}.json`, pages[i]); }
}
try {
  await mkdir(join(dir, 'pages'), { recursive: true });
  await put('site.json', { name: 'Artist', tagline: 'Work', nav: [{ label: 'Work', path: '/work' }, { label: 'About', path: '/about' }, { label: 'Contact', path: '/contact' }] });
  await put('library.json', { schema: 'fabermax_library/1', site: 'sample', images: [{ id: 'art', original: 'a'.repeat(64) + '.webp', width: 2000, height: 1800, title: 'Painting', category: 'paintings', alt: 'A painting', piece: { medium: 'Pastel', size: '20 x 18' } }] });
  for (let i = 0; i < pages.length; i++) await put(`pages/${i}.json`, pages[i]);
  const valid = await check(); assert.equal(valid.ok, true, JSON.stringify(valid)); assert.equal(valid.pages.length, 5);
  for (let i = 0; i < pages.length; i++) {
    for (const [slot, descriptor] of Object.entries(api.allTemplates[i].slots)) {
      const omitted = structuredClone(pages[i]); delete omitted.content[slot];
      if (descriptor.required) await changed(i, omitted, `content.${slot}`);
      else {
        await put(`pages/${i}.json`, omitted);
        try { const result = await check(); assert.equal(result.ok, true, JSON.stringify(result)); }
        finally { await put(`pages/${i}.json`, pages[i]); }
      }
      const bad = structuredClone(pages[i]); bad.content[slot] = wrong(descriptor.type);
      await changed(i, bad, `content.${slot}`);
    }
  }
  const cover = structuredClone(pages[1]); cover.content.categories[0].image = 'absent';
  await changed(1, cover, 'content.categories[0].image');
  const section = structuredClone(pages[3]); section.content.sections[1].image = 'absent';
  await changed(3, section, 'content.sections[1].image');
  const contact = structuredClone(pages[4]); contact.content.image = 'absent';
  await changed(4, contact, 'content.image');
  await changed(2, { ...pages[2], view: 'story' }, 'view');
  await changed(4, { ...pages[4], template: 'Other' }, 'template');
  const four = structuredClone(pages[3]); four.content.sections = sections;
  await put('pages/3.json', four);
  const result = await check(); assert.equal(result.ok, true, JSON.stringify(result));
} finally { await rm(root, { recursive: true, force: true }); }
const spec = await readFile(new URL('../../src/templates/templates.md', import.meta.url), 'utf8');
for (const clause of ['TPL-MED-2', 'TPL-MED-3', 'TPL-CNT-1', 'TPL-CNT-2', 'TPL-CNT-3']) {
  const block = spec.split(`### ${clause}\n`)[1]?.split('\n### ')[0];
  assert.ok(block, `Missing ${clause}`);
  assert.match(block, /Status: Current/);
  assert.match(block, /Verified by:/i);
  assert.match(block, /Gap:/);
  assert.match(block, /(?:media|content)\/(?:index\.ts|story\.ts|contact\.ts|README\.md)/);
  assert.match(block, /tests\/(?:templates|generator)\//);
}
});
