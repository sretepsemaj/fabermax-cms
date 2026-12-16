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

export const homeFooter = `.h-foot { display: flex; justify-content: center; flex-wrap: wrap; gap: 0.5rem 1.4rem; padding: 0.9rem var(--gx) 1.3rem; font-size: 0.72rem; letter-spacing: 0.12em; text-transform: uppercase; color: var(--muted); }`;

export const homeFooterTablet = `@media (--tablet) {
  .h-foot { font-size: 0.8rem; gap: 0.5rem 2rem; }
}`;

export const homeFooterSideways = `@media (--sideways) {
  .h-foot { justify-content: flex-start; }
}`;

export const contentFooter = `.c-page .s-foot { grid-template-columns: none; }`;
