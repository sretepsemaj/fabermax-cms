import type { SiteConfig } from '../../../../features/siteConfig/core/types.ts';
import type { SkinSite } from '../../skin/index.ts';
import { nonblank } from '../../page-photos.ts';
import { escape } from '../escape.ts';
import { usesMeasuredHeader } from './settings.ts';
import { menuCurrent, renderMenu } from '../menu/header-menu.ts';
import { renderViewSwitch } from './view-switch.ts';

export const siteName = (site: SiteConfig): string => site.identity.site_name;
/** @clause DES-HDR-1, DES-PRT-1 */
export function headerBrand(site: SiteConfig): Pick<SkinSite, 'name' | 'logo'> {
  const { logo_path, logo_alt_text } = site.identity;
  const name = siteName(site);
  return { name, ...(nonblank(logo_path) ? { logo: { src: logo_path, alt: nonblank(logo_alt_text) ? logo_alt_text : name } } : {}) };
}

export function addressLogo(site: SkinSite, imageUrl?: (path: string) => string): SkinSite {
  return site.logo && imageUrl ? { ...site, logo: { ...site.logo, src: imageUrl(site.logo.src) } } : site;
}

export const writtenName = (name: string): string => `<a class="s-name" href="/">${escape(name)}</a>`;
const brand = (site: SkinSite) => site.logo === undefined ? writtenName(site.name)
  : `<a class="s-name s-logo" href="/"><img src="${escape(site.logo.src)}" alt="${escape(site.logo.alt)}"></a>`;

const layouts = {
  'logo-site-inline-split':'inline', 'logo-left-links-below-site-left':'adjacent',
  'logo-site-center-links-below-center':'center', 'stacked-centered':'stacked',
  theme_inline_split:'theme', brand_action:'action', 'picture-first':'inline',
};

/** @clause DES-HDR-2, DES-MNU-1 */
function measuredHeader(site: SkinSite, path?: string, viewSwitch?: {href:string;all:boolean}, home = false): string {
  const h = site.header, logo = site.logo;
  const image = logo ? `<a class="pf-logo" href="/"><img data-site-brand-logo src="${escape(logo.src)}" alt="${escape(logo.alt)}"></a>` : '';
  const showName = !logo || h?.show_site_name_with_logo === true;
  const name = showName ? `<a class="s-name" data-site-brand-name href="/">${escape(site.name)}</a>` : '';
  const tagline = home && site.tagline ? `<p class="g-eyebrow">${escape(site.tagline)}</p>` : '';
  const words = name || tagline ? `<div class="pf-words">${name}${tagline}</div>` : '';
  const groups = site.menu ?? site.nav.map(n => ({...n,children:[]}));
  // Fold dense menus even on wide screens; wrapping remains a fallback for text zoom.
  const dense = groups.reduce((n,g) => n + g.label.length + 4, showName ? site.name.length : 0) > 70;
  const layout = layouts[h?.layout_preset ?? 'logo-site-inline-split'] ?? 'inline';
  return `<header class="s-head pf-head pf-${layout}${dense?' pf-fold':''}${home?' h-head':''}" dir="${h?.text_direction==='rtl'?'rtl':'ltr'}"><div data-pf-header-inner><div data-pf-brand>${image}${words}</div><nav class="s-nav" aria-label="Pages">${renderMenu(groups,path)}${viewSwitch ? renderViewSwitch(viewSwitch.href,viewSwitch.all) : ''}</nav></div></header>`;
}

/** @clause DES-GAL-4, DES-HDR-1, DES-HDR-2, DES-KEEP-1, DES-PKG-1, DES-PRT-1, DES-SUB-1 */
export function sharedHeader(site: SkinSite, currentPath?: string, viewSwitch?: { href: string; all: boolean }): string {
  if (usesMeasuredHeader(site)) return measuredHeader(site, currentPath, viewSwitch);
  const current = (path: string) => menuCurrent(path, currentPath) ||
    site.menu?.find(g => g.path === path)?.collapsedPaths?.some(child => menuCurrent(child, currentPath));
  return `<header class="s-head">${brand(site)}<nav class="s-nav" aria-label="Pages">${site.nav.map(n => `<a class="wide${current(n.path) ? ' on' : ''}"${current(n.path) ? ' aria-current="page"' : ''} href="${escape(n.path)}">${escape(n.label)}</a>`).join('')}<details class="menu"><summary>Menu</summary><div class="s-menu">${site.nav.map(n => `<a${current(n.path) ? ' class="on" aria-current="page"' : ''} href="${escape(n.path)}">${escape(n.label)}</a>`).join('')}</div></details>${viewSwitch === undefined ? '' : renderViewSwitch(viewSwitch.href, viewSwitch.all)}</nav></header>`;
}

/** @clause DES-HDR-1, DES-HDR-2, DES-KEEP-1, DES-LOOK-3, DES-PRT-1 */
export function homeHeader(site: SkinSite): string {
  if (usesMeasuredHeader(site)) return measuredHeader(site, '/', undefined, true);
  if (site.ownLook) return sharedHeader(site, '/').replace('class="s-head"', 'class="s-head h-head"').replace(brand(site), `<div class="h-brand">${brand(site)}${site.tagline ? `<p class="g-eyebrow">${escape(site.tagline)}</p>` : ''}</div>`);
  return `<header class="h-head">${brand(site)}${site.tagline === '' ? '' : `<p class="g-eyebrow">${escape(site.tagline)}</p>`}</header>`;
}
