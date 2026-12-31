import assert from 'node:assert/strict';
import { readingFixture } from '../content-reading-fixture.ts';

export const orderWords = ['ORDER lead text', 'ORDER first picture', 'ORDER middle text', 'ORDER second picture'];
/** Only cloned Mary's data is rearranged; both picture mapper branches participate. */
export function interleavedFixture(template = 'content') {
  const { data } = readingFixture();
  const page = data.pages.find((p: any) => p.path === '/about');
  const parts = structuredClone(page.content.sections.find((s: any) => s.layout === 'slot_section.picture_scenes').content.values.sections.slice(0, 2));
  const prose = (id: string, body: string) => ({ id, type: 'slot_section', layout: 'slot_section.text', content: { values: { body } } });
  const feature = { id: 'first-photo', type: 'slot_section', layout: 'slot_section.feature_split', content: { values: { title: 'First photograph', story: orderWords[1], photo: parts[0].image } } };
  parts[1].body = orderWords[3]; delete parts[1].link; delete parts[1].heading;
  const scene = { id: 'second-photo', type: 'slot_section', layout: 'slot_section.picture_scenes', content: { values: { sections: [parts[1]] } } };
  page.template = template;
  page.content.sections = [prose('lead', orderWords[0]), feature, prose('middle', orderWords[2]), scene];
  return { data, page, feature, scene };
}
export function assertWordOrder(html: string) {
  let previous = -1;
  for (const word of orderWords) {
    const at = html.indexOf(word);
    assert.ok(at > previous, word);
    assert.equal(html.indexOf(word, at + word.length), -1);
    previous = at;
  }
}
