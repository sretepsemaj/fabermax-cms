import type { SiteConfig } from '../../features/siteConfig/core/types.ts';
import type { HeaderNavSettings } from '../../features/headerNav/core/types.ts';
import { lookFont, type LookFont } from './fonts.ts';
import { resolveScreenMedia } from './screens/resolve-screen-media.ts';
import { screensCss } from './screens/screens.ts';

/** @clause DES-LOOK-3 */
export type LookHeader = Partial<HeaderNavSettings>;
const pick = (value: unknown, choices: Record<string, string>, fallback: string) => typeof value === 'string' ? choices[value] ?? fallback : fallback;
const color = (value: unknown, fallback: string) => typeof value === 'string' && /^#(?:[a-f\d]{3}|[a-f\d]{6})$/i.test(value) ? value : fallback;
/** @clause DES-LOOK-3 */
export const centeredHeader = (header?: LookHeader) => ['logo-site-center-links-below-center', 'stacked-centered'].includes(header?.layout_preset ?? '');

/** Additive only: default documents and original style strings are untouched.
 * @clause DES-LOOK-1, DES-LOOK-2, DES-LOOK-3
 */
export function applyOwnLook(html: string, site: SiteConfig, header?: LookHeader, href: (path: string) => string = path => path): string {
  if (site.identity.look !== 'own') return html;
  // Named screens only (DES-SCR-1), resolved like every other Picture First stylesheet.
  const css = resolveScreenMedia(screensCss() + ownLookCss(site, header, href));
  return html.replace('</head>', `<style data-site-look="own">${css}</style></head>`);
}

/** The own-look stylesheet before named screens are resolved; checked like Picture First's own.
 * @clause DES-LOOK-1, DES-LOOK-2, DES-LOOK-3, DES-SCR-1
 */
export function ownLookCss(site: SiteConfig, header?: LookHeader, href: (path: string) => string = path => path): string {
  const palette = site.theme.colors?.palette;
  const fonts = site.theme.fonts;
  const primary = lookFont(fonts?.primary);
  const heading = lookFont(fonts?.heading) ?? primary;
  const brand = lookFont(fonts?.brand) ?? primary;
  const nav = lookFont(fonts?.nav) ?? primary;
  const ui = primary?.stack ?? '"Avenir Next", "Segoe UI", system-ui, sans-serif';
  const display = heading?.stack ?? '"Iowan Old Style", Georgia, serif';
  const selected = [...new Set([primary, heading, brand, nav].filter((font): font is LookFont => !!font))];
  const faces = selected.flatMap(font => (font.faces ?? []).map(face => {
    // URLs originate only in our catalogue; the callback applies the deployment prefix once.
    const url = href(face.path).replace(/["<>\\\n\r]/g, c => encodeURIComponent(c));
    return `@font-face{font-family:"${font.family}";src:url("${url}") format('${face.format}');font-weight:${face.weight};font-style:${face.style ?? 'normal'};font-display:swap;${face.unicodeRange ? `unicode-range:${face.unicodeRange};` : ''}}`;
  })).join('\n');
  const spacing = { narrow: '-.01em', normal: '0em', wide: '.08em' };
  const weights = { normal: '400', medium: '500', semibold: '600', bold: '700' };
  const centered = centeredHeader(header);
  const css = `${faces}
:root{color-scheme:light;--wall:${color(palette?.background, '#fbfbf9')};--ink:${color(palette?.text, '#1f1e1c')};--muted:${color(palette?.soft_text, '#6b6862')};--line:${color(palette?.surface, '#e4e2dc')};--chip:${color(palette?.surface, '#f1efea')};--frame:${color(palette?.dark, '#1f1e1c')};--accent:${color(palette?.accent, '#1f1e1c')};--ui:${ui};--display:${display};}
body.g-body{background:var(--wall);color:var(--ink);font-family:var(--ui);}
.g-body h1,.g-body h2,.g-body h3,.g-body h4{font-family:var(--display);}
.g-body a{color:var(--accent);}
.g-body .s-name{font-family:${brand?.stack ?? ui};text-transform:none;font-size:${pick(header?.brand_font_size, {sm:'1rem',md:'1.25rem',lg:'1.5rem',xl:'1.75rem'}, '1.25rem')};font-weight:${pick(header?.brand_font_weight, weights, '500')};letter-spacing:${pick(header?.brand_letter_spacing, spacing, '0em')};color:var(--ink);overflow-wrap:anywhere;min-width:0;}
.g-body .s-nav,.g-body .s-foot nav,.g-body .h-foot{font-family:${nav?.stack ?? ui};text-transform:${pick(header?.nav_text_transform, {none:'none',uppercase:'uppercase',lowercase:'lowercase',capitalize:'capitalize'}, 'none')};letter-spacing:${pick(header?.nav_letter_spacing, spacing, '0em')};font-weight:${pick(header?.nav_font_weight, weights, '400')};font-size:${pick(header?.nav_font_size,{sm:'.875rem',md:'1rem',lg:'1.125rem'},'.875rem')};gap:${pick(header?.link_spacing,{tight:'12px',normal:'20px',wide:'32px'},'20px')};color:var(--muted);}
.g-body .s-nav a,.g-body .s-foot nav a,.g-body .h-foot a{color:inherit;}
.g-body a:hover,.g-body a:focus-visible,.g-body .s-nav a.on,.g-body .s-nav a:hover,.g-body .s-nav a:focus-visible,.g-body .s-nav summary:hover,.g-body .s-nav summary:focus-visible{color:var(--accent);}
.g-body .g-meta,.g-body .g-eyebrow,.g-body .s-foot{color:var(--muted);}
.g-body .s-head,.g-body .s-head:has(>.s-logo){display:flex;position:relative;align-items:center;justify-content:${centered ? 'center' : 'space-between'};flex-direction:${centered ? 'column' : 'row'};gap:${centered ? '.5rem' : '1rem'};box-sizing:border-box;width:100%;padding:1rem var(--gx);text-align:${centered ? 'center' : 'left'};}
.g-body .s-head .s-nav{flex:0 1 auto;align-items:center;flex-wrap:wrap;justify-content:center;max-width:${centered ? '100%' : '65%'};}
.g-body .h-brand{min-width:0;max-width:100%;}
.g-body .s-nav summary,.g-body .s-nav .wide{min-height:44px;align-items:center;}
.g-body .s-nav summary{display:flex;}
.g-body .s-menu{text-align:left;}
.g-body .s-logo{max-width:60%;}
.g-body .s-logo img{max-width:100%;object-fit:contain;}
.g-body .h-head.s-head{grid-area:auto;}
@media (--tablet){.g-body .s-nav .wide{display:flex;}}
@media (--sideways){.g-body .s-nav .wide{display:flex;}}
`;
  return css;
}
