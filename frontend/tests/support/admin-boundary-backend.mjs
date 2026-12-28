export const viewLabel = 'Visiter le site ↗';
export const cookie = 'session=fixture';
export const siteFor = variant => {
  const warm = variant === 'a';
  return {
    id: { a: 11, b: 22, pf: 33 }[variant],
    identity: { site_name: variant === 'pf' ? 'Studio <image> & Co' : 'Studio', page_design: variant === 'pf' ? 'picture_first' : 'classic', look: 'own' },
    seo_defaults: {}, theme: {
      fonts: { primary: warm ? 'georgia' : 'jost', brand: warm ? 'times' : 'cormorant' },
      colors: { page: { bg: warm ? '#ffeecc' : '#224466' } },
      layout: { content_width: warm ? '36rem' : '65rem' }, radius: { card: warm ? '2rem' : '0' },
      scale: { motion: warm ? 'none' : 'lively', pictures: warm ? 'whole' : 'filled', spacing: warm ? 'compact' : 'airy' },
    },
  };
};
const content = { schema: 'page.sections.v1', sections: [] };
export const pages = [
  { id: 1, path: '/', title: 'Home', template: 'home', published: true, content },
  { id: 2, path: '/studio-work/a&b', title: 'Work', template: 'content', published: true, content },
  { id: 3, path: '/not-live', title: 'Private saved page', template: 'content', published: false, content },
];
export const footer = { enabled: true, show_site_name: true, content: { copyright: { mode: 'custom', text: 'Studio copyright' } } };
const templates = ['content','home'].map(value => ({ value, label: value, content_schema: {} }));
const problem = status => Response.json({ ok: false, error: { message: 'Fixture refused' } }, { status });

// Only the authenticated tenant sees its drafts. Record calls so a swallowed API error
// cannot hide a write or an unexpected fallback to a public page lookup.
export function backend(calls) {
  return async (input, init) => {
    const r = new Request(input, init), url = new URL(r.url);
    const host = r.headers.get('x-forwarded-host');
    const variant = host?.split('.')[0];
    if (url.origin !== 'http://api.invalid' || !['a','b','pf'].includes(variant)) throw Error('Unexpected fixture address: '+url+' via '+host);
    const path = url.pathname.replace(/^\/api\/(admin|public)\/v1\//, '');
    const admin = url.pathname.startsWith('/api/admin/v1/');
    calls.push({ method: r.method, admin, path, host, cookie: r.headers.get('cookie') });
    if (admin && r.headers.get('cookie') !== cookie) return problem(401);
    if (r.method === 'POST' && admin && path === 'pages/3/preview') {
      const { content: edits } = await r.json();
      if (!edits || edits.schema !== content.schema) return problem(422);
      return Response.json({ page: { ...pages[2], content: edits } });
    }
    if (path === '/internal/picture-first/pages') return Response.json({ items: pages.filter(p=>p.published), unpublished: false });
    if (path === '/internal/picture-first/copies') return r.method === 'PUT' ? Response.json({}) : problem(404);
    if (r.method !== 'GET') throw Error('Not a read: '+path);
    const items = admin ? pages : pages.filter(p => p.published);
    const json = data => Response.json(data);
    if (path === 'site-config') return json(siteFor(variant));
    if (path === 'footer') return json(footer);
    if (path === 'header-nav') return json({ sticky: variant !== 'a' });
    if (path === 'auth/me') return json({ user: { id: 1 } });
    if (path === 'site-profile') return json({ localization: { admin_locale: 'fr', fallback_locale: 'en' } });
    if (path === 'i18n') return json({ locale: 'fr', messages: url.searchParams.get('namespaces')?.split(',').includes('admin/index/header') ? { 'admin.index.header.view_site': viewLabel } : {} });
    if (path === 'pages') return json({ items });
    if (path === 'menu') return json({ menu: { items: [], hidden: [], can_undo: false } });
    if (path === 'pages/by-path') return json({ page: items.find(p => p.path === url.searchParams.get('path')) });
    if (admin && /^pages\/\d+$/.test(path)) {
      const page = items.find(p => path === 'pages/'+p.id);
      return page ? json({ page }) : problem(404);
    }
    if (path === 'page-templates') return json({ items: templates });
    if (path.startsWith('page-templates/')) return json({ template: templates.find(t => path.endsWith('/'+t.value)) });
    if (['media','auth/sites','slot-layouts','site-config/palettes'].includes(path)) return json({ items: [] });
    if (['site-config/style-guide','custom-domain','export/status'].includes(path)) return json({});
    return problem(404);
  };
}
