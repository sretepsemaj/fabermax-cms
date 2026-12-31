import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { renderAppFrame } from '../../src/site/app-frame.ts';
import { renderSitePage } from '../../src/site/route.ts';
import { content, fabermaxPages } from './fabermax-fixture.ts';

const mary = JSON.parse(readFileSync(new URL('./fixtures/mary/cms-live.json', import.meta.url), 'utf8'));
// FaberMax's own site as ops/sites/fabermax.json saves it: own look, Log in in the header and footer.
const site = { ...mary.site, identity: { ...mary.site.identity, ...content.settings.identity }, theme: content.settings.theme };
const header = { layout_preset: 'logo-site-inline-split', ...content.header };
const baseFooter = {
  id: 1, enabled: true, layout_preset: 'brand-links-copyright', content_width: 'site', text_direction: 'ltr',
  show_logo: false, show_site_name: true, brand_layout: 'stacked', logo_max_height: 'sm', show_page_links: true,
  show_custom_links: false, link_layout: 'inline', show_tagline: false, show_social_links: false, show_copyright: true,
  show_top_border: true, border_thickness: 'thin',
  content: { tagline: '', custom_links: [], social_links: [], copyright: { mode: 'generated', text: '© {year} {site_name}' } },
};
const footer = { ...baseFooter, ...content.footer, content: { ...baseFooter.content, ...content.footer.content } };
const pages = fabermaxPages();
const frame = (current: string[], more: object = {}) => renderAppFrame({ site, pages, header, footer, current, ...more } as any);
const part = (html: string, tag: string) => html.match(new RegExp(`<${tag}\\b[\\s\\S]*?</${tag}>`))?.[0] ?? '';
const plain = (html: string) => html.replace(/ aria-current="(?:page|location)"| class="on"/g, '').replace(/( class="[^"]*?) on"/g, '$1"');

test('DES-APP-1: login is drawn inside the FaberMax site\'s own header and footer, with Log in current', async () => {
  const drawn = frame(['/login', '/admin/auth']);
  assert.equal(drawn.bodyClass, 'g-body');
  assert.match(drawn.before, /^<header class="s-head/);
  assert.match(drawn.after, /^<footer class="s-foot"/);
  // The same drawing as the site's own pages, apart from which link is current.
  const page = await renderSitePage({ ...mary, site, pages, media: [], header, footer, path: '/pricing' });
  assert.equal(page.kind, 'page');
  const html = page.kind === 'page' ? page.html : '';
  assert.equal(plain(drawn.before), plain(part(html, 'header')));
  assert.equal(drawn.after, part(html, 'footer'));
  // Log in is current in both copies of the menu (wide and the phone's Menu); nothing else is.
  const current = [...drawn.before.matchAll(/<a[^>]*aria-current="page"[^>]*>([^<]*)<\/a>/g)].map(m => m[1]);
  assert.ok(current.length >= 1 && current.every(label => label === 'Log in'), String(current));
  assert.doesNotMatch(drawn.before, /signup|Sign up/i, 'no signup link from this rule');
  // The site's own look and base styles go in the head.
  assert.match(drawn.head, /<style data-site-look="own">[\s\S]*--accent:#1e40af/);
  assert.ok(drawn.head.includes('.g-body'));
  assert.doesNotMatch(drawn.head, /<title>|<meta/);
});

test('DES-APP-1: an operator link to /admin/auth shows as current too; signup marks nothing', () => {
  const custom = { ...header, extra_link_label: 'Sign in', extra_link_href: '/admin/auth' };
  const drawn = renderAppFrame({ site, pages, header: custom, footer, current: ['/login', '/admin/auth'] } as any);
  assert.match(drawn.before, /aria-current="page" href="\/admin\/auth">Sign in</);
  assert.doesNotMatch(frame(['/signup', '/admin/signup']).before, /aria-current/);
});

test('DES-APP-1: addresses and the logo follow the deployment prefix', () => {
  const logo = { ...site, identity: { ...site.identity, logo_path: '/media/sites/x/logo.png', logo_alt_text: 'FaberMax' } };
  const drawn = renderAppFrame({ site: logo, pages, header, footer, current: ['/login'], href: (p: string) => `/base${p}`, imageUrl: (p: string) => `/base${p}` } as any);
  assert.match(drawn.before, /src="\/base\/media\/sites\/x\/logo.png"/);
  assert.match(drawn.before, /href="\/base\/login"/);
  assert.doesNotMatch(drawn.before + drawn.after, /href="\/(?!base)/);
});

test('DES-APP-3: settings that cannot be drawn throw for the caller to fall back', () => {
  assert.throws(() => renderAppFrame({ site: { ...site, identity: undefined }, pages, header, footer, current: ['/login'] } as any));
  const bad = [{ ...pages[0], path: '/bad path/..' }];
  assert.throws(() => renderAppFrame({ site, pages: bad, header, footer, current: ['/login'], href: (p: string) => p } as any));
});
