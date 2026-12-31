import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { renderSitePage } from '../../src/site/route.ts';
import { headerExtraLink } from '../../src/site/parts/menu/header-menu.ts';
import { content, fabermaxPages } from './fabermax-fixture.ts';

const mary = JSON.parse(readFileSync(new URL('./fixtures/mary/cms-live.json', import.meta.url), 'utf8'));
// FaberMax with its own look and saved theme, as the content file sets them.
const own = { ...mary.site, identity: { ...mary.site.identity, ...content.settings.identity }, theme: content.settings.theme };
const footer = {
  id: 1, enabled: true, layout_preset: 'brand-links-copyright', content_width: 'site', text_direction: 'ltr',
  show_logo: false, show_site_name: true, brand_layout: 'stacked', logo_max_height: 'sm', show_page_links: true,
  show_custom_links: false, link_layout: 'inline', show_tagline: false, show_social_links: false, show_copyright: true,
  show_top_border: true, border_thickness: 'thin',
  content: { tagline: '', custom_links: [], social_links: [], copyright: { mode: 'generated', text: '© {year} {site_name}' } },
};
const part = (html: string, tag: string) => html.match(new RegExp(`<${tag}\\b[\\s\\S]*?</${tag}>`))?.[0] ?? '';
const draw = async (header: object, foot: object = footer, path = '/') => {
  const result = await renderSitePage({ ...mary, site: own, pages: fabermaxPages(), media: [], header, footer: foot, path });
  assert.equal(result.kind, 'page', JSON.stringify(result));
  return result.kind === 'page' ? result.html : '';
};

test('DES-HDR-3: FaberMax shows Log in after its pages in the header and footer of every page', async () => {
  const withFooter = { ...footer, ...content.footer, content: { ...footer.content, ...content.footer.content } };
  for (const page of content.pages) {
    const html = await draw({ layout_preset: 'logo-site-inline-split', ...content.header }, withFooter, page.path);
    const header = part(html, 'header'), foot = part(html, 'footer');
    assert.match(header, /href="\/login"[^>]*>Log in<\/a>/, `${page.path} header`);
    const order = [...header.matchAll(/href="([^"]+)"[^>]*>([^<]+)<\/a>/g)].map(m => m[2]).filter(label => label !== 'FaberMax');
    // The header lists the menu for wide screens and again in the phone's Menu; Log in ends each.
    const one = [...content.pages.map((p: any) => p.nav_label), 'Log in'];
    assert.ok(order.length > 0 && order.length % one.length === 0, `${page.path} header: ${order}`);
    for (let i = 0; i < order.length; i += one.length) assert.deepEqual(order.slice(i, i + one.length), one, `${page.path} header order`);
    assert.equal(foot.match(/>Log in<\/a>/g)?.length, 1, `${page.path} footer lists Log in once`);
  }
});

test('DES-HDR-3: a header without a whole extra link draws exactly as before', async () => {
  const before = await draw({ layout_preset: 'logo-site-inline-split' });
  for (const header of [
    { extra_link_label: '', extra_link_href: '' },
    { extra_link_label: 'Log in', extra_link_href: '' },
    { extra_link_label: '   ', extra_link_href: '/login' },
  ]) assert.equal(await draw({ layout_preset: 'logo-site-inline-split', ...header }), before, JSON.stringify(header));
});

test('DES-HDR-3: the extra link needs words and an address, trimmed', () => {
  assert.deepEqual(headerExtraLink({ extra_link_label: ' Log in ', extra_link_href: ' /login ' }), { label: 'Log in', path: '/login' });
  assert.equal(headerExtraLink({ extra_link_label: 'Log in' }), undefined);
  assert.equal(headerExtraLink(undefined), undefined);
});
