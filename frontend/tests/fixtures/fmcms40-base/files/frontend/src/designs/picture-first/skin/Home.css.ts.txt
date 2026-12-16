const layers = `
.h-pictures { display: grid; min-width: 0; align-items: center; }
.h-picture { grid-area: 1 / 1; transform: none; }
.h-second { display: none; }
@media (prefers-reduced-motion: no-preference) { .h-motion .h-second { display: flex; } }
@media (prefers-reduced-motion: reduce) { .h-second { display: none !important; } }
`;
/** @clause DES-HDR-1, DES-SID-1 */
const shortHeader = `
@media (--sideways) and (max-height: 500px) {
  .h-head, .h-head:has(> .s-logo) { padding-top: .5rem; align-items: center; }
  .h-head .s-name { font-size: 1.5rem; }
}
`;
export default layers + ".h-page { height: 100svh; overflow: hidden; display: grid; grid-template-rows: auto minmax(0, 1fr) auto; }\n.h-head { text-align: center; padding: 1.4rem var(--gx) 0; display: grid; gap: 0.2rem; }\n.h-head .s-name { font-size: 1.9rem; }\n.h-head .g-eyebrow { font-size: 0.66rem; }\n.h-head:has(> .s-logo) { padding-top: 1.25rem; }\n.h-page .g-stage { position: static; height: auto; min-height: 0; padding: 1rem var(--gx); }\n.h-page .g-photo img { max-height: 50svh; }\n.h-foot { display: flex; justify-content: center; flex-wrap: wrap; gap: 0.5rem 1.4rem; padding: 0.9rem var(--gx) 1.3rem; font-size: 0.72rem; letter-spacing: 0.12em; text-transform: uppercase; color: var(--muted); }\n.h-dots { display: flex; gap: 6px; justify-content: center; margin-top: 0.6rem; }\n.h-dots i { width: 6px; height: 6px; border-radius: 50%; background: var(--line); }\n.h-dots i.on { background: var(--ink); }\n@media (--tablet) {\n  .h-head .s-name { font-size: 2.6rem; }\n}\n@media (--tablet) {\n  .h-page .g-photo img { max-height: 56svh; }\n}\n@media (--tablet) {\n  .h-foot { font-size: 0.8rem; gap: 0.5rem 2rem; }\n}\n@media (--sideways) {\n  .h-head { text-align: left; grid-template-columns: auto 1fr; align-items: baseline; gap: 1.2rem; padding-top: 1.6rem; }\n}\n@media (--sideways) {\n  .h-head:has(> .s-logo) { padding-top: 1.25rem; align-items: center; }\n}\n@media (--sideways) {\n  .h-page .g-stage { max-width: none; width: 100%; box-sizing: border-box; padding-block: 1.5rem; }\n}\n@media (--sideways) {\n  .h-page .g-photo img { max-height: 70svh; }\n}\n@media (--sideways) {\n  .h-dots { justify-content: flex-start; }\n}\n@media (--sideways) {\n  .h-foot { justify-content: flex-start; }\n}\n@media (--laptop) {\n  .h-head .s-name { font-size: 2.4rem; }\n}\n@media (--laptop) {\n  .h-page .g-photo img { max-height: 72svh; }\n}\n" + shortHeader;
