// These fragments occupy distinct positions in the shared, Home and content stylesheets.
/** @clause DES-HDR-1, DES-SID-1 */
export const shortHeader = `
@media (--sideways) and (max-height: 500px) {
  .s-head, .s-head:has(> .s-logo) { align-items: center; padding-block: .5rem; }
  .s-logo img { height: 2.5rem; }
  .s-name { font-size: 1.5rem; }
  .s-nav { font-size: .8125rem; }
  .s-nav .wide { display: flex; align-items: center; min-height: 44px; }
  .s-title h1 { font-size: 1.6rem; }
}
`;

export const baseHeader = `.s-head { display: flex; justify-content: space-between; align-items: baseline; gap: 1rem; padding: 1rem var(--gx); border-bottom: 1px solid var(--line); }
.s-name { font-family: var(--display); font-weight: 500; font-size: 1.3rem; line-height: 1; }
.s-head:has(> .s-logo) { align-items: center; padding-block: 1.25rem 0.5rem; }
.s-logo { display: block; flex: none; }
.s-logo img { display: block; height: 3.3rem; width: auto; filter: brightness(0.984); }
.s-nav { display: flex; gap: 1.4rem; font-size: 0.75rem; letter-spacing: 0.12em; text-transform: uppercase; color: var(--muted); }
.s-nav .on { color: var(--ink); }
.s-nav .wide { display: none; }
.s-head { position: relative; }
.s-nav summary { cursor: pointer; list-style: none; }
.s-nav summary::-webkit-details-marker { display: none; }
.s-menu { position: absolute; z-index: 20; inset-inline: 0; top: 100%; display: grid; padding: 0.5rem var(--gx) 1rem; background: var(--wall); border-bottom: 1px solid var(--line); }
.s-menu a { padding: 0.85rem 0; border-top: 1px solid var(--line); }
.s-menu a:first-child { border-top: 0; }`;

export const baseHeaderTablet = `@media (--tablet) {
  .s-logo img { height: 4.2rem; }
}
@media (--tablet) {
  .s-nav .wide { display: inline; }
}
@media (--tablet) {
  .s-nav .menu { display: none; }
}`;

export const baseHeaderSideways = `@media (--sideways) {
  .s-logo img { height: 3.4rem; }
}
@media (--sideways) {
  .s-nav .wide { display: inline; }
}
@media (--sideways) {
  .s-nav .menu { display: none; }
}`;

export const baseHeaderLaptop = `@media (--laptop) {
  .s-logo img { height: 4.2rem; }
}`;

/** @clause DES-HDR-1, DES-SID-1 */
export const shortHomeHeader = `
@media (--sideways) and (max-height: 500px) {
  .h-head, .h-head:has(> .s-logo) { padding-top: .5rem; align-items: center; }
  .h-head .s-name { font-size: 1.5rem; }
}
`;

export const homeHeader = `.h-head { text-align: center; padding: 1.4rem var(--gx) 0; display: grid; gap: 0.2rem; }
.h-head .s-name { font-size: 1.9rem; }
.h-head .g-eyebrow { font-size: 0.66rem; }
.h-head:has(> .s-logo) { padding-top: 1.25rem; }`;

export const homeHeaderTablet = `@media (--tablet) {
  .h-head .s-name { font-size: 2.6rem; }
}`;

export const homeHeaderSideways = `@media (--sideways) {
  .h-head { text-align: left; grid-template-columns: auto 1fr; align-items: baseline; gap: 1.2rem; padding-top: 1.6rem; }
}
@media (--sideways) {
  .h-head:has(> .s-logo) { padding-top: 1.25rem; align-items: center; }
}`;

export const homeHeaderLaptop = `@media (--laptop) {
  .h-head .s-name { font-size: 2.4rem; }
}`;

export const contentHeader = `.c-page .s-head { flex-wrap: wrap; }`;
