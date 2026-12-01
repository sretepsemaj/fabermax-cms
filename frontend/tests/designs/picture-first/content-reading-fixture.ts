import { readFileSync } from 'node:fs';

/** Operator's proposed split, never written back to fixtures or live data. */
export function readingFixture() {
  const original = JSON.parse(readFileSync(new URL('../fixtures/mary/cms-live.json', import.meta.url), 'utf8'));
  const data = structuredClone(original);
  const about = data.pages.find((p: any) => p.path === '/about');
  const contact = data.pages.find((p: any) => p.path === '/contact');
  const take = (id: string) => {
    const index = about.content.sections.findIndex((s: any) => s.id === id);
    if (index < 0) throw Error('Missing split section ' + id);
    return about.content.sections.splice(index, 1)[0];
  };
  contact.content.sections.splice(1, 0, take('imp_about_more_3'));
  const press = take('org_about_11');
  press.content.values.title = 'Selected press';
  data.pages.push({ id: 102, title: 'Selected press', nav_label: 'Selected press', path: '/about/selected-press', template: 'content', published: true, show_in_nav: true, nav_order: 1, nav_parent_id: about.id, content: { schema: 'page.sections.v1', sections: [press] } });
  return { data, original, about, contact, press };
}
