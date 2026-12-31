import { readFileSync } from 'node:fs';

/** FaberMax's own content file, ops/sites/fabermax.json. */
export const content = JSON.parse(readFileSync(new URL('../../../ops/sites/fabermax.json', import.meta.url), 'utf8'));

/** The pages as backend/app/utils/scripts/apply_site_content.py saves them. */
export function fabermaxPages() {
  return content.pages.map((page: any, n: number) => {
    const slug = page.path.replace(/^\/|\/$/g, '').replaceAll('-', '_') || 'home';
    const sections = page.sections.map((section: any, i: number) => {
      const values = { ...section.content.values };
      for (const key of ['action', 'second_action']) if (values[key]) values[key] = {
        label: values[key].label, target_type: 'external_url', page_id: null,
        href: values[key].href === '$invite' ? content.invite_href : values[key].href,
      };
      return { id: `sec_${slug}_${i + 1}`, type: section.type, layout: section.layout, content: { values } };
    });
    return { id: 900 + n, title: page.title, path: page.path, template: page.template, published: true, show_in_nav: true,
      nav_label: page.nav_label, nav_order: page.nav_order, nav_parent_id: null, seo_title: page.seo_title,
      content: { schema: 'page.sections.v1', sections, ...('show_page_header' in page ? { show_page_header: page.show_page_header } : {}) } };
  });
}
