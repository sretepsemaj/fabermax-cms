import { cookie, footer, siteFor, faberMaxLook } from './admin-boundary-backend.mjs';

const row = (id, path, title, order, parent = null) => ({
  id, title, path, nav_order: order, nav_parent_id: parent, nav_label: `Short ${id}`,
  published: id !== 8, show_in_nav: ![1, 7].includes(id), seo_unchecked: id === 10,
  template: id === 1 ? 'home' : parent ? 'media' : 'content', content: { schema: 'page.sections.v1', sections: [] },
});
// Expected preorder is deliberately different from id, API order and path order.
export const ordered = [row(1, '/', 'Welcome inside', 90), row(2, '/about', 'Meet the maker', 1),
  row(5, '/jewelry', 'Jewelry archives', 2), row(8, '/rings', 'Unfinished rings', 4, 5),
  row(7, '/pendants', 'Private pendants', 9, 5), row(6, '/earrings', 'Enamel <i>earrings</i>', 10, 5),
  row(9, '/glass', 'Blown glass', null, 5), row(10, '/stones', 'Cut stones', null, 5),
  row(4, '/press', 'Selected press', 3), row(3, '/contact', 'Write to the studio', null)];

export const proposal = { profile_key: 'studio', label: 'Studio', description: 'A changed profile',
  default_pages: [{ path: '/proposed', title: 'Proposed <i>page</i>', template: 'content' }], metadata: { site_profile_type_key: 'food_service' } };

export function profileFixture() {
  const state = {
    pages: structuredClone([ordered[4], ordered[8], ordered[3], ordered[6], ordered[9], ordered[7], ordered[0], ordered[1], ordered[5], ordered[2]]),
    profile: { id: 1, profile_key: 'maker', profile_version: '2', label: 'Maker', description: 'A studio', status: 'active',
      localization: { enabled_locales: ['en'], admin_locale: 'en', fallback_locale: 'en' }, agent_notes: 'Owner notes',
      media_vocabulary: { roles: ['hero'], collections: ['prints'] }, template_defaults: { example: 'kept' }, setup_questions: [],
      metadata: { site_profile_type_key: 'home_service', unrelated: 123 } },
    writes: [], refused: [], failPages: false, translation: 'missing',
  };
  const templates = ['home', 'content', 'media'].map(value => ({ value, label: value, content_schema: {} }));
  state.fetch = async (input, init) => {
    const req = new Request(input, init), url = new URL(req.url), path = url.pathname;
    const refuse = () => { state.refused.push(req.method + ' ' + path); throw Error(state.refused.at(-1)); };
    if (url.origin !== 'http://api.invalid' || req.headers.get('x-forwarded-host') !== 'a.fixture.test' || req.headers.get('cookie') !== cookie) return refuse();
    if (req.method !== 'GET') {
      state.writes.push(req.method + ' ' + path);
      if (path !== '/api/admin/v1/site-profile' || req.method !== 'PUT') return refuse();
      state.profile = { id: 1, ...await req.json() };
      return Response.json(state.profile);
    }
    const json = data => Response.json(data);
    switch (path) {
      case '/api/admin/v1/auth/me': return json({ user: { id: 1 } });
      case '/api/admin/v1/auth/sites':
      case '/api/admin/v1/slot-layouts': return json({ items: [] });
      case '/api/admin/v1/pages': return state.failPages ? Response.json({}, { status: 503 }) : json({ items: state.pages });
      case '/api/admin/v1/menu': return json({ menu: { items: [], hidden: [], can_undo: false } });
      case '/api/admin/v1/page-templates': return json({ items: templates });
      case '/api/admin/v1/site-profile': return json(state.profile);
      case '/api/public/v1/media': return json({ items: [] });
      case '/api/public/v1/footer':
      case '/api/admin/v1/footer': return json(footer);
      // DES-APP-2: the admin's look, FaberMax's own site.
      case '/api/public/v1/app-look': return json(faberMaxLook);
      case '/api/admin/v1/site-config': return json(siteFor('a'));
      case '/api/admin/v1/i18n': {
        const messages = { 'admin.site_profile.starter_setup.pages.services': 'Our services', 'admin.site_profile.starter_setup.pages.services.slug': 'our-services' };
        if (url.searchParams.get('namespaces')?.includes('admin/index/actions')) {
          if (state.translation === 'failed') return Response.json({}, { status: 503 });
          if (state.translation === 'present') messages['admin.index.actions.brand'] = 'Translated mark';
        }
        return json({ locale: 'en', fallback_locale: 'en', messages });
      }
      default: return refuse();
    }
  };
  return state;
}
