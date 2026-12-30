// Synthetic public snapshot: deliberately nonalphabetical titles and mixed aspect ratios.
export function gridFixture() {
  const page = (id: number, path: string, template: string, title: string, parent: number | null = null): any => ({ id, path, template, title, published: true, show_in_nav: path === '/work', nav_parent_id: parent, nav_order: id, seo_title: 'Saved SEO', seo_description: 'Saved description', content: { schema: 'page.sections.v1', page_header: { heading: title }, sections: [] } });
  return {
    site: { id: 1, identity: { site_name: 'Grid Studio', page_design: 'picture_first' }, seo_defaults: { title: 'Site SEO', description: 'Site description' } } as any,
    pages: [page(1, '/', 'home', 'Home'), page(2, '/work', 'media', 'Work'), page(3, '/work/studies', 'media', 'Studies', 2), page(4, '/work/empty', 'media', 'Empty', 2), page(5, '/contact', 'contact', 'Contact')],
    media: Array.from({ length: 12 }, (_, i): any => ({ id: i + 1, media_type: 'image', media_role: 'media_image', status: 'published', file_key: `study-${i}`, file_path: `/media/study-${i}.svg`, thumb_path: `/media/study-${i}.svg`, width: [120, 60, 90][i % 3], height: [60, 120, 90][i % 3], title: `Study ${12 - i} <&>`, alt_text: `Whole picture ${i}`, collection: 'work', category: 'studies', slug: `study-${i}`, materials: ['Ink'], size: 'Small', price: '', description: '', is_featured: false })),
  };
}
export const gridSvg = (w: number, h: number) => `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}"><rect width="100%" height="100%" fill="teal"/></svg>`;
