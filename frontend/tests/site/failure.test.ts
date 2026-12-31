import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { MappingError, type MappingReason } from '../../src/site/read/page-photos.ts';
import { ownerFailureMessage } from '../../src/site/failure.ts';
import { renderSitePage } from '../../src/site/route.ts';
import { fromCms } from '../../src/site/read/cms.ts';
import { mapSections } from '../../src/site/read/sections.ts';
import { broken, fixture } from '../support/drawing-failures.mjs';
const fixtureUrl = new URL('./fixtures/mary/cms-live.json', import.meta.url);
const fixtureBytes = readFileSync(fixtureUrl, 'utf8');

const reasons: Record<MappingReason, RegExp> = {
  unsupported_section: /Remove it or use a different section/, missing_photo: /Choose or replace the photo/,
  too_many_pictures: /Remove extra pictures/, missing_text: /Fill in the missing words/,
  unsafe_link: /Correct the link/, invalid_value: /Check and correct the field/,
  missing_title: /Add a page title/, no_pictures: /Add or select pictures/,
};
test('DES-ALL-2: compatible constructor and independent plain owner sentences for every reason', () => {
  const legacy = new MappingError('unchanged technical message');
  assert.ok(legacy instanceof Error); assert.equal(legacy.message, 'unchanged technical message');
  assert.equal(legacy.reasonCode, undefined);
  const messages = new Set();
  for (const [code, correction] of Object.entries(reasons)) {
    const error = new MappingError('private technical <value>', { pagePath: '/about', sectionPosition: 3, sectionId: 'saved-id', reasonCode: code as MappingReason });
    assert.equal(error.pagePath, '/about'); assert.equal(error.sectionPosition, 3); assert.equal(error.sectionId, 'saved-id');
    const message = ownerFailureMessage(error, 'Hero'); messages.add(message);
    assert.match(message, /^Section 3 \(Hero\)/); assert.match(message, correction); assert.doesNotMatch(message, /private|saved-id/);
    assert.match(ownerFailureMessage(error), /^Section 3 /); assert.doesNotMatch(ownerFailureMessage(error), /Hero|undefined/);
    if (code === 'unsupported_section') assert.equal(message, "Section 3 (Hero) can't be shown on a Picture First site. Remove it or use a different section.");
    if (code === 'too_many_pictures') assert.doesNotMatch(message, /four|4/);
  }
  assert.equal(messages.size, 8);
  for (const unknown of [legacy, new Error('private'), null, {}, 'oops']) assert.equal(ownerFailureMessage(unknown), "This page can't be shown in Picture First right now.");
  assert.doesNotMatch(ownerFailureMessage(new MappingError('missing', { reasonCode: 'missing_title', pagePath: '/about' })), /Section/);
});

test('DES-ALL-2: structured Mary mapping and portable reason strings are additive and immutable', async () => {
  for (const [kind, position, id, code, technical] of [
    ['unsupported', 3, 'hero', 'unsupported_section', '/about section 3 (hero): unsupported type/layout slot_section slot_section.hero'],
    ['missing', 3, 'missing', 'missing_photo', '/about section 3 (missing): missing photo /missing'],
    ['fifth', 5, 'picture-5', 'too_many_pictures', '/about section 5 (picture-5): more than four picture sections'],
  ] as const) {
    const { data, page } = broken(kind), before = structuredClone(data);
    assert.throws(() => mapSections(page, fromCms(data.site, data.pages, data.media).library, data.media), (error: unknown) => {
      assert.ok(error instanceof MappingError); assert.equal(error.message, technical);
      assert.equal(error.pagePath, '/about'); assert.equal(error.sectionPosition, position); assert.equal(error.sectionId, id); assert.equal(error.reasonCode, code); return true;
    });
    const result = await renderSitePage({ ...data, path: page.path });
    assert.equal(result.kind, 'classic'); if (result.kind !== 'classic') throw Error('Expected failure');
    assert.ok(result.error instanceof MappingError); assert.equal(result.reason, '/about: ' + technical);
    assert.equal(result.error.message, technical); assert.equal(result.error.sectionPosition, position); assert.equal(result.error.sectionId, id); assert.equal(result.error.reasonCode, code);
    assert.deepEqual(data, before);
  }
  assert.equal(readFileSync(fixtureUrl, 'utf8'), fixtureBytes);
});

test('DES-ALL-2: nested validators retain the CMS section, not a scene or photo index', async () => {
  const cases: [any, MappingReason][] = [
    [{ sections: [{ body: 'Words', image: { path: '/missing' } }] }, 'missing_photo'],
    // DES-ORD-1: a picture may stand alone; with a heading it still needs words.
    [{ sections: [{ heading: 'Heading', body: '', image: {} }] }, 'missing_text'],
    [{ sections: [{ body: '', image: {} }] }, 'missing_photo'],
    [{ sections: [null] }, 'invalid_value'],
    [{ sections: Array.from({ length: 5 }, () => ({})) }, 'too_many_pictures'],
  ];
  for (const [values, reasonCode] of cases) {
    const { data, page } = broken();
    page.content.sections[2] = { id: 'scenes', type: 'slot_section', layout: 'slot_section.picture_scenes', content: { values } };
    const result = await renderSitePage({ ...data, path: '/about' });
    assert.equal(result.kind, 'classic'); if (result.kind !== 'classic') throw Error('Expected failure');
    assert.equal(result.error.sectionPosition, 3); assert.equal(result.error.sectionId, 'scenes'); assert.equal(result.error.reasonCode, reasonCode);
  }
  const { data, page } = broken();
  page.content.sections[2] = { type: 'slot_section', layout: 'slot_section.contact_visit', content: { values: { socials: [{ link: { label: 'Bad', href: 'javascript:alert(1)' } }] } } };
  const result = await renderSitePage({ ...data, path: '/about' });
  assert.equal(result.kind, 'classic'); if (result.kind !== 'classic') throw Error('Expected failure');
  assert.equal(result.error.reasonCode, 'unsafe_link'); assert.equal(result.error.sectionPosition, 3); assert.equal(result.error.sectionId, undefined);
});

test('DES-ALL-2: Home and page-wide failures retain context; programming failures still throw', async () => {
  for (const mode of ['unsupported', 'overflow', 'missing', 'empty', 'title']) {
    const data = structuredClone(fixture), home = data.pages.find((page: any) => page.path === '/');
    const photo = { photo: { path: '/missing', alt: 'Photo' } };
    home.content.sections = mode === 'unsupported' ? [{ id: 'home-old', type: 'rich_text', layout: 'rich_text.default', content: { heading: 'Words', body: 'Saved words.' } }] : mode === 'empty' || mode === 'title' ? [] : [{ id: 'photos', type: 'slot_section', layout: 'slot_section.gallery_strip', content: { values: { photos: mode === 'overflow' ? Array.from({ length: 13 }, () => photo) : [photo] } } }];
    if (mode === 'empty') data.media = [];
    const page = mode === 'title' ? data.pages.find((page: any) => page.path === '/about') : home;
    if (mode === 'title') page.title = '';
    const result = await renderSitePage({ ...data, path: page.path });
    assert.equal(result.kind, 'classic'); if (result.kind !== 'classic') throw Error('Expected failure');
    assert.equal(result.error.pagePath, page.path);
    assert.equal(result.error.reasonCode, ({ unsupported: 'unsupported_section', overflow: 'too_many_pictures', missing: 'missing_photo', empty: 'no_pictures', title: 'missing_title' } as const)[mode as 'unsupported']);
    assert.equal(result.error.sectionPosition, mode === 'empty' || mode === 'title' ? undefined : 1);
  }
  const sentinel = Error('callback programming error');
  await assert.rejects(renderSitePage({ ...structuredClone(fixture), path: '/about', imageUrl: () => { throw sentinel; } }), error => error === sentinel);
});
