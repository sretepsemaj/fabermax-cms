import type { SkinSite } from '../../style/index.ts';
import type { LookHeader } from './lettering.ts';
import { resolveScreenMedia } from '../../screens/resolve-screen-media.ts';
import { screensCss } from '../../screens/screens.ts';
import { menuStyles } from '../menu/styles.ts';

// Neutral controls for the original, per-screen Picture First drawing. A later
// edit opts back into measured settings, rather than silently ignoring the edit.
const preserved = {
  layout_preset:'picture-first', sticky:false, header_height:'standard', content_width:'site', text_direction:'ltr',
  show_site_name_with_logo:false, brand_font_size:'md', brand_font_weight:'semibold', brand_letter_spacing:'normal',
  brand_gap:'normal', brand_max_logo_height:'md', nav_font_size:'md', nav_font_weight:'normal', nav_text_transform:'none',
  nav_letter_spacing:'normal', link_spacing:'normal', show_bottom_border:true, border_thickness:'thin',
} as const satisfies LookHeader;

/** @clause DES-KEEP-1 */
export function usesMeasuredHeader(site: SkinSite): boolean {
  const h = site.header;
  if (site.menu?.some(g => g.children.length || g.path === '/' || !site.nav.some(n => n.path === g.path))) return true;
  return !!h && (Object.keys(preserved) as (keyof typeof preserved)[])
    .some(key => h[key] !== undefined && h[key] !== preserved[key]);
}

// A long menu folds on smaller screens; a laptop always lists it, wrapping if needed.
// Only folded headers receive this, so every other page keeps its exact bytes.
const laptopLinks = `@media (--laptop) {@media (height > 500px) {.pf-head.pf-fold .pf-desktop {display:flex} .pf-head.pf-fold details.menu {display:none}}}
`;

/** @clause DES-HDR-1, DES-HDR-2 */
export function applyHeaderStyles(html: string, site: SkinSite): string {
  if (!usesMeasuredHeader(site)) return html;
  const h = site.header ?? {};
  const value = <T extends string>(v: T | undefined, map: Record<T,string | number>, fallback: T) => map[v ?? fallback] ?? map[fallback];
  const weight = {normal:400,medium:500,semibold:600,bold:700};
  const tracking = {narrow:'-.01em',normal:'0em',wide:'.08em'};
  const logo = Number(value(h.brand_max_logo_height,{sm:28,md:36,lg:48,xl:64},'md')) * (h.layout_preset === 'brand_action' ? 1.5 : 1);
  const nameSize = value(h.brand_font_size,{sm:1,md:1.25,lg:1.5,xl:1.75},'md');
  const inner = '[data-pf-header-inner]', brand = '[data-pf-brand]';
  const centeredName = '.pf-head:is(.pf-center,.pf-stacked):not(:has([data-site-brand-logo]))';
  const desktop = `
    .pf-head:not(.pf-fold) .pf-desktop {display:flex}
    .pf-head:not(.pf-fold) details.menu {display:none}
    .pf-center ${inner}, .pf-stacked ${inner} {flex-direction:column; justify-content:center; text-align:center; gap:0}
    .pf-stacked ${brand} {flex-direction:column}
    .pf-adjacent:has([data-site-brand-logo]) ${inner} {display:grid; grid-template-columns:auto minmax(0,1fr); gap:0 var(--brand-gap)}
    .pf-adjacent:has([data-site-brand-logo]) ${brand} {grid-area:1/1/3/3;display:grid;grid-template-columns:subgrid;grid-template-rows:subgrid;pointer-events:none}
    .pf-adjacent ${brand} > * {pointer-events:auto}
    .pf-adjacent ${brand} > .pf-logo {grid-area:1/1/3/2}
    .pf-adjacent ${brand} > .pf-words {grid-area:1/2;align-self:end}
    .g-body .pf-adjacent .s-nav {grid-area:2/2;align-self:start;justify-content:start}
    .pf-adjacent:not(:has([data-site-brand-logo])) ${inner} {flex-direction:column;align-items:start;gap:0}
  `;
  const css = `
.g-body header.pf-head {box-sizing:border-box;display:flex;align-items:center;justify-content:center;position:${h.sticky === false?'relative':'sticky'};top:0;z-index:21;background:var(--wall);padding:0;width:100%;text-align:start;
  min-height:${value(h.header_height,{compact:56,standard:72,tall:88,xtall:104},'standard')}px;
  border-bottom:${h.show_bottom_border === false?0:value(h.border_thickness,{none:0,thin:1,medium:2,thick:3},'thin')}px solid var(--line);
  --brand-gap:${value(h.brand_gap,{tight:6,normal:10,wide:16},'normal')}px;--link-gap:${value(h.link_spacing,{tight:12,normal:20,wide:32},'normal')}px;}
.pf-head ${inner} {box-sizing:border-box;width:100%;max-width:${value(h.content_width,{site:'72rem',wide:'90rem',full:'100%'},'site')};padding:.25rem ${h.layout_preset==='theme_inline_split'?'var(--gx)':h.content_width==='full'?'1.5rem':'1rem'};display:flex;align-items:center;justify-content:space-between;gap:1rem;min-width:0;overflow-wrap:anywhere}
.pf-head ${brand} {display:flex;align-items:center;gap:var(--brand-gap);min-width:0;max-width:100%}
.pf-head .pf-words {min-width:0}
.pf-head .pf-logo {min-width:0;display:flex;align-items:center;min-height:44px;color:var(--ink)}
.pf-head [data-site-brand-logo] {height:${logo}px;max-width:min(32vw,100%);width:auto;object-fit:contain}
.g-body .pf-head [data-site-brand-name] {display:inline-flex;align-items:center;min-height:44px;color:var(--ink);text-transform:none;font-size:${nameSize}rem;font-weight:${value(h.brand_font_weight,weight,'semibold')};letter-spacing:${value(h.brand_letter_spacing,tracking,'normal')}}
.g-body .pf-head .s-nav {display:flex;align-items:center;justify-content:end;max-width:100%;flex-wrap:nowrap;gap:var(--link-gap);font-size:${value(h.nav_font_size,{sm:'.875',md:1,lg:1.125},'md')}rem;font-weight:${value(h.nav_font_weight,weight,'normal')};letter-spacing:${value(h.nav_letter_spacing,tracking,'normal')};text-transform:${h.nav_text_transform==='uppercase'?'uppercase':'none'}}
${site.logo ? `.pf-head ~ .s-title h1 {font-size:min(1.6rem,${logo}px)}
@media (--tablet) {.pf-head ~ .s-title h1 {font-size:min(1.9rem,${logo}px)}}
@media (--laptop) {.pf-head ~ .s-title h1 {font-size:min(2.1rem,${logo}px)}}
.pf-head ~ .p-piece h1 {font-size:min(1.75rem,${logo}px)}
.pf-head ~ .not-found h1 {font-size:min(clamp(24px,4vw,40px),${logo}px)}` : ''}
${menuStyles}
.pf-action .s-nav .pf-last {padding-inline:.8rem;border:1px solid currentColor}
@media (--tablet) {${desktop}}
@media (--sideways) {@media (height > 500px) {${desktop}}}
${/<header class="[^"]*\bpf-fold\b/.test(html) ? laptopLinks : ''}@media (--sideways) and (max-height: 500px) {
  /* One horizontal lane with a native Menu leaves room for the painting. */
  .g-body header.pf-head {min-height:44px}
  .g-body header.pf-head ${inner} {display:flex;flex-direction:row;justify-content:space-between;padding-block:0}
  .pf-head [data-site-brand-logo] {max-height:2.5rem}
  .g-body .pf-head [data-site-brand-name] {display:block;line-height:44px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;font-size:min(1.5rem,${nameSize}rem)}
  .pf-head .g-eyebrow {margin:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .pf-head ~ .s-title h1,.pf-head ~ .not-found h1,.pf-head ~ .p-piece h1 {font-size:${site.logo ? `min(1.6rem,${logo}px)` : '1.6rem'}}
  /* Keep a centred name above the folded links. The name's tap area extends
     into its own middle column, clear of Menu and the gallery switch. */
  .g-body ${centeredName} ${inner} {display:grid;grid-template-columns:1fr minmax(0,2fr) 1fr;gap:0;text-align:center}
  ${centeredName} ${brand} {grid-column:2;justify-self:center;position:relative}
  .g-body ${centeredName} [data-site-brand-name] {min-height:0;line-height:1;font-size:min(1.35rem,${nameSize}rem)}
  ${centeredName} [data-site-brand-name]::after {content:'';position:absolute;inset:0 0 auto;height:44px}
  ${centeredName} .g-eyebrow {position:absolute;top:100%;inset-inline:0;pointer-events:none}
  .g-body ${centeredName} .s-nav {grid-column:3;grid-row:2;justify-self:end}
}
`;
  return html.replace('</head>', () => `<style>${resolveScreenMedia(screensCss()+css)}</style></head>`);
}
