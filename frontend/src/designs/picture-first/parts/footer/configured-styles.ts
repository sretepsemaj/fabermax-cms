// The historical four Classic keys share the same brand and navigation lanes.
const lanes = `
  [data-pf-footer]:not([data-layout="centered_v2"]) [data-pf-footer-body]:has([data-pf-footer-brand] + nav) {grid-template-columns:minmax(0,1fr) minmax(0,2fr)}
  [data-layout="compact"] [data-pf-footer-body] {align-items:center}
  [data-links="columns"] [data-pf-footer-links]:has(> div + div),
  .s-foot:not([data-layout="compact"],[data-layout="centered_v2"],[data-layout="brand_navigation"],[data-links="stacked"]) [data-pf-footer-links]:has(> div + div) {display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}
  [data-layout="columns_v2"] [data-pf-footer-body] {gap:4rem}
  [data-layout="brand_navigation"] [data-pf-footer-body] {align-items:center}
  [data-layout="brand_navigation"] [data-pf-footer-body] nav {justify-self:end}
  .h-foot[data-layout="brand_navigation"] [data-pf-footer-inner] {justify-content:flex-end}
`;
/** @clause DES-FTR-1 */
export const configuredStyles = `
.g-body [data-pf-footer] {display:block;padding:0;width:100%;border-top:var(--foot-border) solid var(--line);overflow-wrap:anywhere}
[data-pf-footer-inner] {box-sizing:border-box;max-width:var(--foot-width);margin:auto;padding:2rem 1rem;display:grid;gap:1.5rem}
.s-foot[data-layout="brand_navigation"] [data-pf-footer-inner] {padding-block:3rem 1.5rem}
.s-foot[data-layout="columns_v2"] [data-pf-footer-inner] {padding-block:3rem}
.h-foot [data-pf-footer-inner] {display:flex;align-items:start;flex-wrap:wrap;gap:.5rem 1.2rem;padding-block:.9rem}
[data-pf-footer-body],[data-pf-footer-brand] {display:grid;align-content:start;gap:1rem;min-width:0}
[data-pf-footer-identity],[data-pf-footer-links],[data-pf-footer-meta],[data-pf-footer-social],[data-pf-footer-page-links],[data-pf-footer-custom-links] {display:flex;align-items:start;flex-wrap:wrap;gap:.5rem 1.2rem;min-width:0}
[data-pf-footer-identity] {align-items:center}
[data-brand="stacked"] [data-pf-footer-identity] {flex-direction:column;align-items:start}
[data-pf-footer-identity] img {height:var(--foot-logo);max-width:100%;object-fit:contain}
.g-body [data-pf-footer] nav {display:block;min-width:0}
[data-links="stacked"] :is([data-pf-footer-links],[data-pf-footer-social]),[data-pf-footer]:not([data-links="inline"]) :is([data-pf-footer-page-links],[data-pf-footer-custom-links]) {flex-direction:column}
[data-links="columns"] [data-pf-footer-social] {display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}
[data-links="columns"] [data-pf-footer-links],[data-layout="columns_v2"] [data-pf-footer-links] {gap:1rem 2rem}
[data-pf-footer-meta] {justify-content:space-between;border-top:1px solid var(--line);padding-top:1rem}
[data-pf-footer][data-layout="centered_v2"] {text-align:center}
[data-layout="centered_v2"] :is([data-pf-footer-inner],[data-pf-footer-body],[data-pf-footer-brand]) {justify-items:center;justify-content:center}
[data-layout="centered_v2"] :is([data-pf-footer-meta],[data-pf-footer-identity],[data-pf-footer-links],[data-pf-footer-page-links],[data-pf-footer-custom-links],[data-pf-footer-social]) {justify-content:center;align-items:center}
[data-layout="centered_v2"] [data-pf-footer-meta] {flex-direction:column}
@media (--tablet) {${lanes}}
@media (--sideways) {${lanes}}
`;
