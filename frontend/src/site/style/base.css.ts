import { shortHeader, baseHeader, baseHeaderTablet, baseHeaderSideways, baseHeaderLaptop } from '../parts/header/styles.ts';
import { baseFooter, baseFooterSideways } from '../parts/footer/styles.ts';

export default `:root {
  color-scheme: light;
  --wall: #fbfbf9; --ink: #1f1e1c; --muted: #6b6862; --line: #e4e2dc; --chip: #f1efea; --frame: #1f1e1c;
  --display: "Iowan Old Style", Georgia, serif;
  --ui: "Avenir Next", "Segoe UI", system-ui, sans-serif;
}
html, body { margin: 0; }
.g-body { --gx: var(--side); margin: 0; background: var(--wall); color: var(--ink); font-family: var(--ui); font-size: 16px; line-height: 1.55; }
.g-body a { color: inherit; text-decoration: none; }
${baseHeader}
.s-title { padding: 2.25rem var(--gx) 0; display: grid; gap: 0.4rem; }
.s-title h1 { font-family: var(--display); font-weight: 500; font-size: 1.6rem; line-height: 1.05; margin: 0; }
.s-title p { margin: 0; color: var(--muted); max-width: 32rem; }
${baseFooter}
.g-stage { position: sticky; top: 0; height: 100svh; box-sizing: border-box; display: grid; align-content: center; justify-items: center; gap: 1.1rem; padding: 3rem var(--gx) 2rem; --wx: 0px; --wy: 14px; }
.g-photo { margin: 0; display: flex; justify-content: center; min-width: 0; opacity: var(--pic, 1); transform: scale(calc(0.97 + 0.03 * var(--pic, 1))); will-change: opacity, transform; }
.g-photo img { display: block; max-width: 100%; max-height: 58svh; width: auto; height: auto; object-fit: contain; }
.g-words { display: grid; gap: 0.3rem; text-align: center; min-width: 0; max-width: 22rem; opacity: var(--words, 1); transform: translate(calc(var(--wx) * (1 - var(--words, 1))), calc(var(--wy) * (1 - var(--words, 1)))); will-change: opacity, transform; }
.g-eyebrow { font-size: 0.7rem; letter-spacing: 0.14em; text-transform: uppercase; color: var(--muted); margin: 0; }
.g-words h2 { font-family: var(--display); font-weight: 500; font-size: 1.75rem; line-height: 1.1; margin: 0; text-wrap: balance; }
.g-meta { color: var(--muted); margin: 0; font-size: 0.9375rem; }
.g-ask { margin: 0.5rem 0 0; font-size: 0.8125rem; letter-spacing: 0.08em; text-transform: uppercase; }
${baseHeaderTablet}
@media (--tablet) {
  .s-title h1 { font-size: 1.9rem; }
}
@media (--tablet) {
  .g-stage { gap: 1.6rem; padding: 4rem var(--gx) 2.5rem; }
}
@media (--tablet) {
  .g-photo img { max-height: 64svh; max-width: min(100%, 44rem); }
}
@media (--tablet) {
  .g-words { max-width: 30rem; }
}
@media (--tablet) {
  .g-words h2 { font-size: 2.25rem; }
}
${baseHeaderSideways}
${baseFooterSideways}
@media (--sideways) {
  .g-stage { grid-template-columns: minmax(0, 1.4fr) minmax(14rem, 1fr); justify-items: stretch; align-items: center; gap: 2.5rem; padding: 2rem var(--gx); max-width: 76rem; margin-inline: auto; --wx: 18px; --wy: 0px; }
}
@media (--sideways) {
  .g-photo img { max-height: 78svh; }
}
@media (--sideways) {
  .g-words { text-align: left; max-width: 24rem; }
}
@media (--sideways) {
  .g-words h2 { font-size: 2.1rem; }
}
${baseHeaderLaptop}
@media (--laptop) {
  .s-title h1 { font-size: 2.1rem; }
}
@media (--laptop) {
  .s-title { padding-top: 3.5rem; }
}
@media (--laptop) {
  .g-stage { grid-template-columns: minmax(0, 1.6fr) minmax(18rem, 1fr); gap: 4rem; padding: 3rem var(--gx); max-width: 84rem; }
}
@media (--laptop) {
  .g-words { gap: 0.5rem; padding-left: 2rem; border-left: 1px solid var(--line); }
}
@media (--laptop) {
  .g-words h2 { font-size: 2.75rem; }
}
@media (prefers-reduced-motion: reduce) { .g-photo, .g-words { opacity: 1 !important; transform: none !important; } }
` + shortHeader;
