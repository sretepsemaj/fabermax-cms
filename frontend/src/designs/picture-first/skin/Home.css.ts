import { shortHomeHeader, homeHeader, homeHeaderTablet, homeHeaderSideways, homeHeaderLaptop } from '../parts/header/styles.ts';
import { homeFooter, homeFooterTablet, homeFooterSideways } from '../parts/footer/styles.ts';

const layers = `
.h-pictures { display: grid; min-width: 0; align-items: center; }
.h-picture { grid-area: 1 / 1; transform: none; }
.h-second { display: none; }
@media (prefers-reduced-motion: no-preference) { .h-motion .h-second { display: flex; } }
@media (prefers-reduced-motion: reduce) { .h-second { display: none !important; } }
`;
export default layers + `.h-page { height: 100svh; overflow: hidden; display: grid; grid-template-rows: auto minmax(0, 1fr) auto; }
${homeHeader}
.h-page .g-stage { position: static; height: auto; min-height: 0; padding: 1rem var(--gx); }
.h-page .g-photo img { max-height: 50svh; }
${homeFooter}
.h-dots { display: flex; gap: 6px; justify-content: center; margin-top: 0.6rem; }
.h-dots i { width: 6px; height: 6px; border-radius: 50%; background: var(--line); }
.h-dots i.on { background: var(--ink); }
${homeHeaderTablet}
@media (--tablet) {
  .h-page .g-photo img { max-height: 56svh; }
}
${homeFooterTablet}
${homeHeaderSideways}
@media (--sideways) {
  .h-page .g-stage { max-width: none; width: 100%; box-sizing: border-box; padding-block: 1.5rem; }
}
@media (--sideways) {
  .h-page .g-photo img { max-height: 70svh; }
}
@media (--sideways) {
  .h-dots { justify-content: flex-start; }
}
${homeFooterSideways}
${homeHeaderLaptop}
@media (--laptop) {
  .h-page .g-photo img { max-height: 72svh; }
}
` + shortHomeHeader;
