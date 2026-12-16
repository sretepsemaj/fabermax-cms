import type { SiteConfig } from '../../../../features/siteConfig/core/types.ts';
import { ownHeaderCss, type LookHeader } from '../header/lettering.ts';
import { lookFont, type LookFont } from '../../fonts.ts';
import { resolveScreenMedia } from '../../screens/resolve-screen-media.ts';
import { screensCss } from '../../screens/screens.ts';

const color = (value: unknown, fallback: string) => typeof value === 'string' && /^#(?:[a-f\d]{3}|[a-f\d]{6})$/i.test(value) ? value : fallback;

/** @clause DES-LOOK-1, DES-PRT-1 */
export const usesOwnLook = (site: SiteConfig): boolean => site.identity.look === 'own';

/** Additive only: default documents and original style strings are untouched.
 * @clause DES-LOOK-1, DES-LOOK-3, DES-PRT-1
 */
export function applyOwnLook(html: string, site: SiteConfig, header?: LookHeader, href: (path: string) => string = path => path): string {
  if (!usesOwnLook(site)) return html;
  // Named screens only (DES-SCR-1), resolved like every other Picture First stylesheet.
  const css = resolveScreenMedia(screensCss() + ownLookCss(site, header, href));
  return html.replace('</head>', `<style data-site-look="own">${css}</style></head>`);
}

/** The own-look stylesheet before named screens are resolved; checked like Picture First's own.
 * @clause DES-LOOK-2, DES-PKG-1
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
  const { lettering, layout } = ownHeaderCss(header, brand?.stack ?? ui, nav?.stack ?? ui);
  return `${faces}
:root{color-scheme:light;--wall:${color(palette?.background, '#fbfbf9')};--ink:${color(palette?.text, '#1f1e1c')};--muted:${color(palette?.soft_text, '#6b6862')};--line:${color(palette?.surface, '#e4e2dc')};--chip:${color(palette?.surface, '#f1efea')};--frame:${color(palette?.dark, '#1f1e1c')};--accent:${color(palette?.accent, '#1f1e1c')};--ui:${ui};--display:${display};}
body.g-body{background:var(--wall);color:var(--ink);font-family:var(--ui);}
.g-body h1,.g-body h2,.g-body h3,.g-body h4{font-family:var(--display);}
.g-body a{color:var(--accent);}
${lettering}
.g-body a:hover,.g-body a:focus-visible,.g-body .s-nav a.on,.g-body .s-nav a:hover,.g-body .s-nav a:focus-visible,.g-body .s-nav summary:hover,.g-body .s-nav summary:focus-visible{color:var(--accent);}
.g-body .g-meta,.g-body .g-eyebrow,.g-body .s-foot{color:var(--muted);}
${layout}
`;
}
