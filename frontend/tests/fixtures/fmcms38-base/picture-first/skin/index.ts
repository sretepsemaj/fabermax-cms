import type { LookHeader } from '../look.ts';
import { PICTURE_FIRST_CURVE } from "../motion/curve.ts";
import base from './base.css.ts';
import { renderViewSwitch } from '../templates/media/view-switch.ts';
import Home from './Home.css.ts';
import Media from './Media.css.ts';
import Piece from './Piece.css.ts';
import Content from './Content.css.ts';

/** @clause DES-HDR-1, DES-PKG-1 */
export interface SkinSite {
  name: string;
  tagline: string;
  ownLook?: boolean;
  header?: LookHeader;
  nav: readonly { label: string; path: string }[];
  /** The site's logo, shown in place of the name in every header. */
  logo?: { src: string; alt: string };
  /** False when the site's footer settings hide the written name. */
  footerName?: boolean;
}

// Text input only. Attribute escaping is not URL scheme validation.
function escape(value: string): string {
  return value.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);
}
const name = (site: SkinSite) => `<a class="s-name" href="/">${escape(site.name)}</a>`;
// Headers show the logo when the site has one; the footer shows the written name unless its settings hide it.
const brand = (site: SkinSite) => site.logo === undefined ? name(site)
  : `<a class="s-name s-logo" href="/"><img src="${escape(site.logo.src)}" alt="${escape(site.logo.alt)}"></a>`;
const links = (site: SkinSite) => site.nav.map(n => `<a href="${escape(n.path)}">${escape(n.label)}</a>`).join('');

/** @clause DES-CMS-1, DES-HDR-1, DES-LOOK-3, DES-PKG-1, DES-SUB-1 */
export const pictureFirst = {
  curve: PICTURE_FIRST_CURVE,
  /** @clause DES-PKG-1*/
  tokens: {
    colors: {
      light: { wall: '#fbfbf9', ink: '#1f1e1c', muted: '#6b6862', line: '#e4e2dc', chip: '#f1efea', frame: '#1f1e1c' },
    },
    fonts: { display: '"Iowan Old Style", Georgia, serif', ui: '"Avenir Next", "Segoe UI", system-ui, sans-serif' },
  },
  symbols: [],
  /** @clause DES-GAL-4 */
  sharedHeader(site: SkinSite, currentPath?: string, viewSwitch?: { href: string; all: boolean }): string {
    const current = (path: string) => path === currentPath || currentPath?.startsWith(path + '/') === true;
    return `<header class="s-head">${brand(site)}<nav class="s-nav" aria-label="Pages">${site.nav.map(n => `<a class="wide${current(n.path) ? ' on' : ''}"${current(n.path) ? ' aria-current="page"' : ''} href="${escape(n.path)}">${escape(n.label)}</a>`).join('')}<details class="menu"><summary>Menu</summary><div class="s-menu">${site.nav.map(n => `<a${current(n.path) ? ' class="on" aria-current="page"' : ''} href="${escape(n.path)}">${escape(n.label)}</a>`).join('')}</div></details>${viewSwitch === undefined ? '' : renderViewSwitch(viewSwitch.href, viewSwitch.all)}</nav></header>`;
  },
  sharedFooter(site: SkinSite): string {
    return `<footer class="s-foot">${site.footerName === false ? '' : name(site)}<nav aria-label="Pages">${links(site)}</nav>${site.tagline === '' ? '' : `<p>${escape(site.tagline)}</p>`}</footer>`;
  },
  homeHeader(site: SkinSite): string {
    if (site.ownLook) return pictureFirst.sharedHeader(site, '/').replace('class="s-head"', 'class="s-head h-head"').replace(brand(site), `<div class="h-brand">${brand(site)}${site.tagline ? `<p class="g-eyebrow">${escape(site.tagline)}</p>` : ''}</div>`);
    return `<header class="h-head">${brand(site)}${site.tagline === '' ? '' : `<p class="g-eyebrow">${escape(site.tagline)}</p>`}</header>`;
  },
  homeFooter(site: SkinSite): string {
    return `<nav class="h-foot" aria-label="Pages">${links(site)}</nav>`;
  },
  styles: {
    base, Home, Media, Content, Piece,
  },
};
