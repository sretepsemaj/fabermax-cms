/** @clause DES-MNU-2 */
export const menuStyles = `
.pf-head .pf-desktop {display:none;gap:var(--link-gap);align-items:center;flex-wrap:wrap}
.pf-head details.menu {display:block}
.pf-head .s-nav a,.pf-head .s-nav summary {display:flex;align-items:center;min-height:44px;box-sizing:border-box}
.pf-head .s-nav summary {min-width:44px;justify-content:center;cursor:pointer}
.pf-head .s-menu {gap:var(--link-gap);max-height:60svh;overflow:auto;text-align:start}
.pf-head .pf-children {padding-inline-start:1.5rem;display:grid;gap:var(--link-gap)}
.pf-head [data-pf-menu-group] {position:relative;display:flex;align-items:center}
.pf-head .pf-submenu {position:absolute;top:100%;inset-inline-end:0;min-width:min(12rem,80vw);background:var(--wall);padding:.5rem;display:none;max-height:60svh;overflow:auto}
.pf-head [data-pf-menu-group]:is(:hover,:focus-within,:has(details[open])) .pf-submenu {display:grid;gap:var(--link-gap)}
`;

// These fragments occupy distinct positions in the shared, Home and content stylesheets.
/** @clause DES-SUB-1 */
export const contentMenu = `.s-title:has(> .s-hidden) .c-navigation { font-family: var(--display); font-size: 1.3rem; letter-spacing: 0; text-transform: none; gap: 0 1.6rem; }`;

/** @clause DES-SUB-1 */
export const contentMenuLinks = `.c-navigation { display: flex; flex-wrap: wrap; gap: .25rem 1.4rem; font-size: .8125rem; letter-spacing: .12em; text-transform: uppercase; color: var(--muted); }
.c-navigation a { display: flex; align-items: center; min-height: 44px; }
.c-navigation [aria-current] { color: var(--ink); text-decoration: underline; text-underline-offset: .3em; }`;
