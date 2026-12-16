import type { FooterSettings } from '../../../../features/footer/core/types.ts';
import type { SkinSite } from '../../skin/index.ts';
import { writtenName } from '../header/index.ts';
import { escape } from '../escape.ts';

export type FooterOptions = Pick<FooterSettings, 'show_site_name'>;
type FooterSite = Pick<SkinSite, 'name' | 'tagline' | 'nav' | 'footerName'>;

/** @clause DES-HDR-1, DES-PRT-1 */
export function footerDisplay(settings?: FooterOptions): Pick<SkinSite, 'footerName'> {
  return settings?.show_site_name === false ? { footerName: false } : {};
}

const links = (site: FooterSite) => site.nav.map(n => `<a href="${escape(n.path)}">${escape(n.label)}</a>`).join('');

/** @clause DES-HDR-1, DES-PKG-1, DES-PRT-1 */
export function sharedFooter(site: FooterSite): string {
  return `<footer class="s-foot">${site.footerName === false ? '' : writtenName(site.name)}<nav aria-label="Pages">${links(site)}</nav>${site.tagline === '' ? '' : `<p>${escape(site.tagline)}</p>`}</footer>`;
}

/** @clause DES-PRT-1 */
export function homeFooter(site: FooterSite): string {
  return `<nav class="h-foot" aria-label="Pages">${links(site)}</nav>`;
}
