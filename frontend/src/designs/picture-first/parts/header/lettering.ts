import type { HeaderNavSettings } from '../../../../features/headerNav/core/types.ts';

/** @clause DES-LOOK-3 */
export type LookHeader = Partial<HeaderNavSettings>;
const pick = (value: unknown, choices: Record<string, string>, fallback: string) => typeof value === 'string' ? choices[value] ?? fallback : fallback;
/** @clause DES-LOOK-3 */
export const centeredHeader = (header?: LookHeader) => ['logo-site-center-links-below-center', 'stacked-centered'].includes(header?.layout_preset ?? '');

/** @clause DES-LOOK-3, DES-PRT-1 */
export function ownHeaderCss(header: LookHeader | undefined, brandFont: string, navFont: string): { lettering: string; layout: string } {
  const spacing = { narrow: '-.01em', normal: '0em', wide: '.08em' };
  const weights = { normal: '400', medium: '500', semibold: '600', bold: '700' };
  const centered = centeredHeader(header);
  const lettering = `.g-body .s-name{font-family:${brandFont};text-transform:none;font-size:${pick(header?.brand_font_size, {sm:'1rem',md:'1.25rem',lg:'1.5rem',xl:'1.75rem'}, '1.25rem')};font-weight:${pick(header?.brand_font_weight, weights, '500')};letter-spacing:${pick(header?.brand_letter_spacing, spacing, '0em')};color:var(--ink);overflow-wrap:anywhere;min-width:0;}
.g-body .s-nav,.g-body .s-foot nav,.g-body .h-foot{font-family:${navFont};text-transform:${pick(header?.nav_text_transform, {none:'none',uppercase:'uppercase',lowercase:'lowercase',capitalize:'capitalize'}, 'none')};letter-spacing:${pick(header?.nav_letter_spacing, spacing, '0em')};font-weight:${pick(header?.nav_font_weight, weights, '400')};font-size:${pick(header?.nav_font_size,{sm:'.875rem',md:'1rem',lg:'1.125rem'},'.875rem')};gap:${pick(header?.link_spacing,{tight:'12px',normal:'20px',wide:'32px'},'20px')};color:var(--muted);}
.g-body .s-nav a,.g-body .s-foot nav a,.g-body .h-foot a{color:inherit;}`;
  const layout = `.g-body .s-head,.g-body .s-head:has(>.s-logo){display:flex;position:relative;align-items:center;justify-content:${centered ? 'center' : 'space-between'};flex-direction:${centered ? 'column' : 'row'};gap:${centered ? '.5rem' : '1rem'};box-sizing:border-box;width:100%;padding:1rem var(--gx);text-align:${centered ? 'center' : 'left'};}
.g-body .s-head .s-nav{flex:0 1 auto;align-items:center;flex-wrap:wrap;justify-content:center;max-width:${centered ? '100%' : '65%'};}
.g-body .h-brand{min-width:0;max-width:100%;}
.g-body .s-nav summary,.g-body .s-nav .wide{min-height:44px;align-items:center;}
.g-body .s-nav summary{display:flex;}
.g-body .s-menu{text-align:left;}
.g-body .s-logo{max-width:60%;}
.g-body .s-logo img{max-width:100%;object-fit:contain;}
.g-body .h-head.s-head{grid-area:auto;}
@media (--tablet){.g-body .s-nav .wide{display:flex;}}
@media (--sideways){.g-body .s-nav .wide{display:flex;}}`;
  return { lettering, layout };
}
