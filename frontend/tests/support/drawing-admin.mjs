import { appendFileSync } from 'node:fs';
import { fixture, broken, text } from './drawing-failures.mjs';
export const cases = ['editor-copy', 'editor-empty', 'editor-copy-fails', 'editor-good', 'editor-fixed', 'editor-classic', 'editor-unknown', 'editor-draft', 'editor-backend', 'editor-escaped', 'list-pf', 'list-fixed', 'list-classic', 'list-backend'];
export const stamp = '2026-04-05T06:07:08Z';
export const sentence = "Section 3 (Hero) can't be shown on a Picture First site. Remove it or use a different section.";
export const generic = "This page can't be shown in Picture First right now.";
export const layouts = [{ key: 'slot_section.hero', label: 'Hero', description: 'Heading', source: '<section><h2 data-slot="title" data-kind="text"></h2></section>', css: '', slots: [{ name: 'title', kind: 'text' }] }];
export function record(event) { appendFileSync(process.env.DRAWING_JOURNAL, JSON.stringify({ key: globalThis.__drawingCase, ...event }) + '\n'); }
export function setup(key) {
  globalThis.__drawingCase = key;
  const { page: bad } = broken(); bad.id = 232; bad.path = '/broken'; bad.title = 'Broken page'; bad.nav_parent_id = null;
  bad.content.sections[2].content = { ...bad.content.sections[2].content, source: layouts[0].source, slots: layouts[0].slots, css: '' };
  const good = { ...structuredClone(bad), id: 231, path: '/good', title: 'Good page' };
  const photo = fixture.pages.find(page => page.path === '/about').content.sections.find(s => s.layout === 'slot_section.picture_scenes').content.values.sections[0].image;
  good.content.sections = [text('one'), text('two'), { id: 'photo', type: 'slot_section', layout: 'slot_section.feature_split', content: { values: { title: 'Photo', story: 'Words', photo } } }];
  const draft = { ...structuredClone(bad), id: 233, title: 'Draft page', path: '/draft', published: false };
  if (key.endsWith('fixed')) bad.content = structuredClone(good.content);
  if (key === 'editor-escaped') bad.content.sections[2].id = '<script>window.__technicalLeak=true</script>';
  const site = structuredClone(fixture.site);
  site.identity.page_design = key.includes('classic') ? 'classic' : key.includes('unknown') ? 'unknown' : 'picture_first';
  const pages = [good, bad, draft];
  globalThis.__cmsForwardedRequestHeaders = () => ({ 'x-forwarded-host': 'fixture.test' });
  globalThis.fetch = async (input, init) => {
    const req = new Request(input, init), url = new URL(req.url), path = url.pathname;
    record({ type: 'request', path, method: req.method, host: req.headers.get('x-forwarded-host'), cookie: req.headers.has('cookie'), authorization: req.headers.has('authorization') });
    if (url.origin !== 'http://backend.invalid:4200' || req.method !== 'GET') throw Error('Unexpected diagnostic request');
    if (path === '/api/admin/v1/site-config') return Response.json(site);
    if (path === '/api/public/v1/pages') return Response.json({ items: pages.filter(page => page.published) });
    if (path === '/api/public/v1/media') {
      if (key.endsWith('backend')) throw Error('private backend failure');
      return Response.json({ items: fixture.media });
    }
    if (path === '/api/public/v1/footer') return Response.json({ show_site_name: true });
    if (path === '/api/admin/v1/slot-layouts') return Response.json({ items: layouts });
    if (path === '/internal/picture-first/copies') {
      if (key === 'editor-copy-fails') throw Error('copy unavailable');
      if (key === 'editor-copy') return Response.json({ html: '<html><body>PRIVATE_KEPT_HTML<script>window.__copyLeak=true</script></body></html>', drawn_at: stamp });
      return new Response(null, { status: 404 });
    }
    record({ type: 'unexpected', path }); throw Error('Unmocked diagnostic endpoint ' + path);
  };
  return { pages, page: key === 'editor-good' ? good : key === 'editor-draft' ? draft : bad };
}
