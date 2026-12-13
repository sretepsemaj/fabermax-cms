import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { renderSitePage } from '../../../src/designs/picture-first/site.ts';

export const fixture = JSON.parse(readFileSync(new URL('../fixtures/mary/cms-live.json', import.meta.url), 'utf8'));
export const at = (data: any, path: string) => data.pages.find((page: any) => page.path === path);
export const strip = (photos: any[], id = 'own') => ({ id, type: 'slot_section', layout: 'slot_section.gallery_strip', content: { values: { photos } } });
export function own(count = 8) {
  const data = structuredClone(fixture);
  const images = data.media.filter((image: any) => image.media_type === 'image' && image.width > 0 && image.height > 0);
  const rows = Array.from({ length: count }, (_, i) => ({ photo: { path: images[i % images.length].file_path, alt: `Own photo ${i + 1} <&>"` }, ...(i % 2 ? { title: `Title ${i + 1} <&>` } : {}), ...(i % 3 === 1 || i === 2 ? { label: `Label ${i + 1} <&>` } : {}), link: { href: '/contact', label: 'Do not select item link' } }));
  at(data, '/').content.sections = [strip([], 'empty'), strip(rows), strip([{ ...rows[0], title: 'Later strip' }], 'later'), { id: 'cta', type: 'slot_section', layout: 'slot_section.call_to_action', content: { values: { action: { label: 'Browse saved work', href: '/pastels' } } } }];
  for (const image of data.media) Object.assign(image, { media_role: 'content_image', collection: null, category: null, slug: null, title: '', is_featured: false });
  return { data, rows };
}
export const emptyTitle = 'White Sands National Monument Series is SOLD OUT';
export const emptyIntro = 'All of these paintings have found homes.';
export const emptyPath = '/pastels/white-sands';
export function emptyGallery() {
  const data = structuredClone(fixture), parent = at(data, '/pastels');
  const sample = data.pages.find((p: any) => p.template === 'media' && p.nav_parent_id === parent.id);
  data.pages.push({ ...structuredClone(sample), id: 987654, path: emptyPath, title: emptyTitle, nav_label: emptyTitle, nav_order: 1.5, seo_title: null, content: { sections: [], show_page_header: true, page_header: { heading: emptyTitle, intro: emptyIntro } } });
  return data;
}
export const children = (data: any) => data.pages.filter((p: any) => p.published && p.template === 'media' && p.nav_parent_id === at(data, '/pastels').id).sort((a: any, b: any) => (a.nav_order ?? Infinity) - (b.nav_order ?? Infinity) || a.id - b.id);
export async function html(data: any, path: string, extra = {}) {
  const before = structuredClone(data), result = await renderSitePage({ ...data, path, ...extra });
  assert.equal(result.kind, 'page', JSON.stringify(result)); assert.deepEqual(data, before);
  if (result.kind !== 'page') throw Error('Not a page');
  return result.html;
}
export const decode = (s: string) => s.replace(/&(quot|amp|lt|gt|#39);/g, (_, key: 'quot' | 'amp' | 'lt' | 'gt' | '#39') => ({ quot: '"', amp: '&', lt: '<', gt: '>', '#39': "'" })[key]!);
export const slides = (doc: string) => JSON.parse(decode(doc.match(/data-slides="([^"]+)"/)![1]));
