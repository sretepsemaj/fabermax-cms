import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { renderSitePage } from '../../../src/designs/picture-first/site.ts';
import { pictureFirstDraws, projectSection, projectMedia, sectionDraws } from '../../../src/designs/picture-first/draws.ts';
import { renderBase } from './offer-base.mjs';

const bytes = readFileSync(new URL('../fixtures/mary/cms-live.json', import.meta.url), 'utf8');
const fixture = JSON.parse(bytes);
test('DES-ALL-3: byte parity, recursive projections, compatibility separation and immutable inputs', () => {
  const original = readFileSync(new URL('../../../src/designs/picture-first/draws.json', import.meta.url), 'utf8');
  assert.equal(original, readFileSync(new URL('../../../../backend/app/cms/picture_first_draws.json', import.meta.url), 'utf8'));
  assert.deepEqual(JSON.parse(original), pictureFirstDraws);
  assert.ok(pictureFirstDraws.rendering.homeLayouts.includes('slot_section.feature_split'));
  assert.equal(sectionDraws('home', 'slot_section', 'slot_section.feature_split'), undefined);
  for (const template of ['content', 'contact']) for (const layout of pictureFirstDraws.rendering.layouts.slot_section) assert.ok(sectionDraws(template, 'slot_section', 'slot_section.' + layout));
  const section = { id: 's', type: 'slot_section', layout: 'slot_section.gallery_strip', content: { source: 'compiled', values: { title: 'Hidden', photos: [{ photo: { source: 'path', path: '/media/p.webp', alt: 'Photo', shape: 'square', link: { label: 'No', href: '/no' } }, title: 'Shown', label: 'Shown too', caption: 'No', link: { label: 'No', href: '/no' } }] } } };
  const before = structuredClone(section);
  const projected = projectSection('home', section);
  assert.deepEqual(projected.content.values, { photos: [{ photo: { source: 'path', path: '/media/p.webp', alt: 'Photo' }, title: 'Shown', label: 'Shown too' }] });
  assert.equal(projected.content.source, 'compiled');
  assert.deepEqual(section, before);
  const legacy = { ...section, layout: 'slot_section.custom' };
  assert.deepEqual(projectSection('home', legacy), legacy);
  assert.deepEqual(projectMedia({ show_page_header: false, page_header: { heading: 'Gallery', intro: 'Words', eyebrow: 'No' }, display: { layout_variant: 'flow' }, links: [] }), { show_page_header: false, page_header: { heading: 'Gallery', intro: 'Words' } });
});

test('DES-ALL-3: every successful Mary page and picture retains the complete base document', async () => {
  // The supplied frozen e3a32c75 routing/mapping reference shares only unchanged
  // drawing dependencies; no candidate hashes or old goldens were recaptured.
  const paths = [...new Set<string>([...fixture.pages.filter((p: any) => p.published).map((p: any) => p.path), ...fixture.media.filter((m: any) => m.media_type === 'image' && m.media_role === 'media_image' && m.collection && m.category && m.slug).map((m: any) => `/${m.collection}/${m.category}/${m.slug}`)])];
  assert.ok(paths.length > 5);
  for (const path of paths) {
    const input = structuredClone(fixture);
    const expected = await renderBase({ ...structuredClone(fixture), path });
    const actual = await renderSitePage({ ...input, path });
    assert.equal(expected.kind, 'page', path);
    assert.deepEqual(actual, expected, path);
    assert.deepEqual(input, fixture);
  }
  assert.equal(readFileSync(new URL('../fixtures/mary/cms-live.json', import.meta.url), 'utf8'), bytes);
});
