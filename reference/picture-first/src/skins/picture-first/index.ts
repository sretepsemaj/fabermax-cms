import { PICTURE_FIRST_CURVE } from "../../motion/curve.ts";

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

/** @clause SKN-PKG-1, SKN-PKG-3 */
export const pictureFirst = {
  curve: PICTURE_FIRST_CURVE,
  /** @clause SKN-PKG-3 */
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
    return `<footer class="s-foot">${name(site)}<nav aria-label="Pages">${links(site)}</nav><p>${escape(site.tagline)}</p></footer>`;
  },
  homeHeader(site: SkinSite): string {
    return `<header class="h-head">${name(site)}<p class="g-eyebrow">${escape(site.tagline)}</p></header>`;
  },
  homeFooter(site: SkinSite): string {
    return `<nav class="h-foot" aria-label="Pages">${links(site)}</nav>`;
  },
  styles: {
    base: new URL('./base.css', import.meta.url),
    Home: new URL('./Home.css', import.meta.url),
    Media: new URL('./Media.css', import.meta.url),
    Content: new URL('./Content.css', import.meta.url),
  },
};
