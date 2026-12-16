import type { FooterSettings } from '../../../../features/footer/core/types.ts';
import type { SkinSite } from '../../skin/index.ts';
import { writtenName } from '../header/index.ts';
import { escape } from '../escape.ts';
import { resolveScreenMedia } from '../../screens/resolve-screen-media.ts';
import { screensCss } from '../../screens/screens.ts';
import { configuredStyles } from './configured-styles.ts';

export type StoredFooter = Omit<FooterSettings, 'id'> & Partial<Pick<FooterSettings, 'id'>>;
export type FooterOptions = Pick<FooterSettings, 'show_site_name'> | StoredFooter;
type FooterSite = Pick<SkinSite, 'name' | 'tagline' | 'nav' | 'logo' | 'footerName' | 'footer'>;

// Legacy callers could supply extra fields alongside show_site_name. Only a
// complete drawing record opts into the new renderer (id and updated_at are metadata).
function hasFullSettings(s: FooterOptions): s is StoredFooter {
  if (!('content' in s) || !s.content) return false;
  const { tagline, copyright, custom_links, social_links } = s.content;
  return [s.enabled, s.show_site_name, s.show_logo, s.show_page_links, s.show_custom_links,
    s.show_social_links, s.show_tagline, s.show_copyright, s.show_top_border].every(v => typeof v === 'boolean')
    && [s.layout_preset, s.content_width, s.text_direction, s.brand_layout, s.logo_max_height,
      s.link_layout, s.border_thickness, tagline, copyright?.mode, copyright?.text].every(v => typeof v === 'string')
    && Array.isArray(custom_links) && custom_links.every(l => typeof l?.id === 'string'
      && typeof l.label === 'string' && typeof l.href === 'string' && typeof l.target === 'string')
    && Array.isArray(social_links) && social_links.every(l => typeof l?.id === 'string'
      && typeof l.label === 'string' && typeof l.href === 'string' && typeof l.platform === 'string');
}

/** @clause DES-HDR-1, DES-PRT-1 */
export function footerDisplay(settings?: FooterOptions): Pick<SkinSite, 'footerName' | 'footer'> {
  if (settings && hasFullSettings(settings)) return { footer: settings };
  return settings?.show_site_name === false ? { footerName: false } : {};
}

// Only the neutral geometry uses the historical markup. The visible values still
// come from the footer record, including the name switch and independent tagline.
function originalGeometry(s: StoredFooter): boolean {
  return s.layout_preset === 'picture-first' && s.content_width === 'full' && s.text_direction === 'ltr'
    && !s.show_logo && s.show_page_links && !s.show_custom_links && !s.show_social_links && !s.show_copyright
    && s.link_layout === 'inline' && s.show_top_border && s.border_thickness === 'thin';
}

/** @clause DES-FTR-1, DES-FTR-2 */
export function footerStyles(site: FooterSite): string {
  return site.footer?.enabled && !originalGeometry(site.footer) ? configuredStyles : '';
}

export function applyFooterStyles(html: string, site: FooterSite): string {
  const css = footerStyles(site);
  return css ? html.replace('</head>', () => `<style>${resolveScreenMedia(screensCss() + css)}</style></head>`) : html;
}

const links = (site: FooterSite) => site.nav.map(n => `<a href="${escape(n.path)}">${escape(n.label)}</a>`).join('');
const group = (hook: string, body: string) => body ? `<div data-pf-footer-${hook}>${body}</div>` : '';

function ownerLink(label: string, address: string, blank: boolean): string {
  let href = address.trim();
  if (!href || !label.trim() || /[\\\u0000-\u001f\u007f]/.test(href)) return '';
  if (/^(?:[a-z][a-z0-9+.-]*:|\/\/)/i.test(href)) {
    if (!/^(?:https?:\/\/|\/\/|mailto:|tel:)/i.test(href)) return '';
  } else if (!/^[?#]/.test(href)) {
    if (!href.startsWith('/')) href = '/' + href;
    const segments = href.split(/[?#]/, 1)[0].split('/');
    if (segments.some(segment => /^\.{1,2}$/.test(segment.replace(/%2e/ig, '.')))) return '';
  }
  return `<a data-site-address href="${escape(href)}"${blank ? ' target="_blank" rel="noopener noreferrer"' : ''}>${escape(label)}</a>`;
}

function draw(site: FooterSite, home: boolean): string {
  const s = site.footer;
  if (s && !s.enabled) return '';
  const pages = !s || s.show_page_links ? links(site) : '';
  const tagline = s ? (s.show_tagline ? s.content.tagline : '') : site.tagline;
  const name = (s ? s.show_site_name : site.footerName !== false) ? writtenName(site.name) : '';
  if (!s || originalGeometry(s)) {
    return home ? `<nav class="h-foot" aria-label="Pages">${pages}</nav>`
      : `<footer class="s-foot">${name}<nav aria-label="Pages">${pages}</nav>${tagline === '' ? '' : `<p>${escape(tagline)}</p>`}</footer>`;
  }

  const custom = s.show_custom_links ? s.content.custom_links.map(l => ownerLink(l.label, l.href, l.target === 'blank')).join('') : '';
  const social = s.show_social_links ? group('social', s.content.social_links.map(l => ownerLink(l.label, l.href, true)).join('')) : '';
  const destinations = group('links', group('page-links', pages) + group('custom-links', custom));
  const logo = !home && s.show_logo && site.logo ? `<img src="${escape(site.logo.src)}" alt="${escape(site.logo.alt)}">` : '';
  const brand = home ? '' : group('brand', group('identity', logo + name) + (tagline ? `<p>${escape(tagline)}</p>` : ''));
  const copy = s.content.copyright;
  const text = copy.mode === 'generated' ? '© {year} {site_name}' : copy.text;
  const copyright = !home && s.show_copyright && copy.mode !== 'hidden' && text ? `<p>${escape(text.replaceAll('{year}', String(new Date().getFullYear())).replaceAll('{site_name}', () => site.name))}</p>` : '';
  const socialNav = social ? `<nav aria-label="Social links">${social}</nav>` : '';
  const meta = group('meta', s.layout_preset === 'brand_navigation' ? copyright + socialNav : socialNav + copyright);
  const body = home ? destinations + social : group('body', brand + (destinations ? `<nav aria-label="Footer">${destinations}</nav>` : '')) + meta;
  const size = ({ sm: 28, md: 36, lg: 48 }[s.logo_max_height] || 28) * (s.layout_preset === 'brand_navigation' ? 2 : 1);
  const border = s.show_top_border ? { none: 0, thin: 1, medium: 2, thick: 3 }[s.border_thickness] : 0;
  const width = s.content_width === 'full' ? '100%' : s.content_width === 'wide' ? '90rem' : '72rem';
  const tag = home ? 'nav' : 'footer';
  return `<${tag} class="${home ? 'h-foot' : 's-foot'}" data-pf-footer${home ? ' aria-label="Footer"' : ''} dir="${s.text_direction === 'rtl' ? 'rtl' : 'ltr'}" data-layout="${escape(s.layout_preset)}" data-links="${escape(s.link_layout)}" data-brand="${escape(s.brand_layout)}" style="--foot-width:${width};--foot-logo:${size}px;--foot-border:${border}px"><div data-pf-footer-inner>${body}</div></${tag}>`;
}

/** @clause DES-FTR-1, DES-HDR-1, DES-KEEP-1, DES-PKG-1, DES-PRT-1 */
export function sharedFooter(site: FooterSite): string { return draw(site, false); }

/** @clause DES-FTR-2, DES-KEEP-1, DES-PRT-1 */
export function homeFooter(site: FooterSite): string { return draw(site, true); }
