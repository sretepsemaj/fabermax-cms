import saved from '../site/fixtures/mary/cms-live.json' with { type: 'json' };
// Tests deliberately mutate legacy and malformed values beyond the current CMS types.
/** @type {any} */
export const fixture = saved;
export const text = id => ({ id, type: 'slot_section', layout: 'slot_section.text', content: { values: { title: 'Words', body: 'Saved words.' } } });
export function broken(kind = 'unsupported') {
  const data = structuredClone(fixture), page = data.pages.find(page => page.path === '/about');
  const part = page.content.sections.find(section => section.layout === 'slot_section.picture_scenes').content.values.sections[0];
  const photo = id => ({ id, type: 'slot_section', layout: 'slot_section.feature_split', content: { values: { title: 'Picture', story: 'Saved words.', photo: structuredClone(part.image) } } });
  page.content.sections = kind === 'fifth' ? Array.from({ length: 5 }, (_, i) => photo('picture-' + (i + 1))) : [text('one'), text('two'), kind === 'missing'
    ? { ...photo('missing'), content: { values: { title: 'Picture', story: 'Saved words.', photo: { path: '/missing', alt: 'Missing' } } } }
    : { id: 'hero', type: 'slot_section', layout: 'slot_section.hero', content: { values: { title: 'Hero' } } }];
  return { data, page };
}
