// These fragments occupy distinct positions in the shared, Home and content stylesheets.
/** @clause DES-SUB-1 */
export const contentMenu = `.s-title:has(> .s-hidden) .c-navigation { font-family: var(--display); font-size: 1.3rem; letter-spacing: 0; text-transform: none; gap: 0 1.6rem; }`;

/** @clause DES-SUB-1 */
export const contentMenuLinks = `.c-navigation { display: flex; flex-wrap: wrap; gap: .25rem 1.4rem; font-size: .8125rem; letter-spacing: .12em; text-transform: uppercase; color: var(--muted); }
.c-navigation a { display: flex; align-items: center; min-height: 44px; }
.c-navigation [aria-current] { color: var(--ink); text-decoration: underline; text-underline-offset: .3em; }`;
