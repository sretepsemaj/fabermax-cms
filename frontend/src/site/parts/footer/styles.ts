// These fragments occupy distinct positions in the shared, Home and content stylesheets.
export const baseFooter = `.s-foot { border-top: 1px solid var(--line); padding: 2rem var(--gx) 2.5rem; display: grid; gap: 1rem; font-size: 0.875rem; color: var(--muted); }
.s-foot .s-name { color: var(--ink); }
.s-foot nav { display: flex; flex-wrap: wrap; gap: 0.6rem 1.4rem; letter-spacing: 0.12em; text-transform: uppercase; font-size: 0.75rem; }
.s-foot p { margin: 0; }`;

export const baseFooterSideways = `@media (--sideways) {
  .s-foot { grid-template-columns: auto 1fr auto; align-items: baseline; }
}
@media (--sideways) {
  .s-foot nav { justify-content: center; }
}
@media (--sideways) {
  .s-foot:not(:has(> .s-name)) { grid-template-columns: 1fr auto; }
}
@media (--sideways) {
  .s-foot:not(:has(> .s-name)) nav { justify-content: start; }
}`;

/** Measure wrapped labels, using the same nav lettering under either look.
 * @clause DES-FTR-3
 */
export const rowSpace = `.h-row-space { visibility: hidden; flex-wrap: wrap; gap: 0.5rem 1.4rem; padding: 0.9rem var(--gx) 1.3rem; font-size: 0.72rem; }
.g-body .h-page .h-row-space { max-width: none; }
.g-body .h-row-space[data-links] { display: block; padding: 0; border-top: var(--foot-border) solid transparent; overflow-wrap: anywhere; }
.h-row-groups { box-sizing: border-box; max-width: var(--foot-width); margin: auto; padding: .9rem 1rem; display: flex; align-items: start; flex-wrap: wrap; gap: .5rem 1.2rem; }
.h-row-space[data-links="stacked"] [data-pf-footer-social] { flex-direction: column; }
.h-row-space:not([data-links="inline"]) :is([data-pf-footer-page-links],[data-pf-footer-custom-links]) { flex-direction: column; }`;

export const rowSpaceTablet = `@media (--tablet) {
  .h-row-space { font-size: 0.8rem; gap: 0.5rem 2rem; }
}`;

export const afterHome = `.h-page + .s-foot { overflow-wrap: anywhere; grid-template-columns: none; }`;

export const contentFooter = `.c-page .s-foot { grid-template-columns: none; }`;
