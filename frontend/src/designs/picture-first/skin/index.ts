import { PICTURE_FIRST_CURVE } from "../motion/curve.ts";
import base from './base.css.ts';
import Home from './Home.css.ts';
import Media from './Media.css.ts';
import Piece from './Piece.css.ts';
import Content from './Content.css.ts';

/** @clause DES-PKG-1 */
export interface SkinSite {
  name: string;
  tagline: string;
  nav: readonly { label: string; path: string }[];
}

// Text input only. Attribute escaping is not URL scheme validation.
function escape(value: string): string {
  return value.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);
}
const name = (site: SkinSite) => `<a class="s-name" href="/">${escape(site.name)}</a>`;
const links = (site: SkinSite) => site.nav.map(n => `<a href="${escape(n.path)}">${escape(n.label)}</a>`).join('');

/** @clause DES-CMS-1, DES-PKG-1 */
export const pictureFirst = {
  curve: PICTURE_FIRST_CURVE,
  /** @clause DES-PKG-1*/
  tokens: {
    colors: {
      light: { wall: '#fbfbf9', ink: '#1f1e1c', muted: '#6b6862', line: '#e4e2dc', chip: '#f1efea', frame: '#1f1e1c' },
      dark: { wall: '#151514', ink: '#ecebe7', muted: '#a29f98', line: '#2c2b29', chip: '#232220', frame: '#3a3936' },
    },
    fonts: { display: '"Iowan Old Style", Georgia, serif', ui: '"Avenir Next", "Segoe UI", system-ui, sans-serif' },
  },
  symbols: [],
  sharedHeader(site: SkinSite, currentPath?: string): string {
    return `<header class="s-head">${name(site)}<nav class="s-nav" aria-label="Pages">${site.nav.map(n => `<a class="wide${n.path === currentPath ? ' on' : ''}" href="${escape(n.path)}">${escape(n.label)}</a>`).join('')}<a class="menu" href="#menu">Menu</a></nav></header>`;
  },
  sharedFooter(site: SkinSite): string {
    return `<footer class="s-foot">${name(site)}<nav aria-label="Pages">${links(site)}</nav>${site.tagline === '' ? '' : `<p>${escape(site.tagline)}</p>`}</footer>`;
  },
  homeHeader(site: SkinSite): string {
    return `<header class="h-head">${name(site)}${site.tagline === '' ? '' : `<p class="g-eyebrow">${escape(site.tagline)}</p>`}</header>`;
  },
  homeFooter(site: SkinSite): string {
    return `<nav class="h-foot" aria-label="Pages">${links(site)}</nav>`;
  },
  styles: {
    base, Home, Media, Content, Piece,
  },
};
