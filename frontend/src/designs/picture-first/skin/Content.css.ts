/** Reading scenes grow for imported prose; content pictures stay fully shown and only words keep an opacity floor.
 * @clause DES-CNT-1, DES-CNT-2, DES-CON-2, DES-SID-1, DES-SUB-1
 */
const contentStyles = `
.c-track { height: auto; min-height: 125svh; position: relative; }
.c-page { overflow-wrap: anywhere; }
.c-page .s-head { flex-wrap: wrap; }
.c-page .s-foot { grid-template-columns: none; }
.c-page .c-track .g-stage { height: auto; min-height: 100svh; }
.c-track .g-photo { opacity: 1; transform: none; }
.c-track .g-words { opacity: max(.5, var(--words, 1)); transform: none; text-align: left; justify-self: stretch; max-width: 34rem; margin-inline: auto; }
.c-track .g-photo img { max-height: 42svh; }
.c-body { margin: .35rem 0 0; text-wrap: pretty; }
.c-body, .c-text-body, .c-answer { white-space: pre-wrap; overflow-wrap: anywhere; }
.c-body p, .c-text-body p, .c-answer p { margin: 0; }\n.c-body, .c-text-body, .c-answer { display: grid; align-content: start; row-gap: 1em; }\n.c-answer { row-gap: .55rem; }\n.s-hidden { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }\n.s-title:has(> .s-hidden) .c-navigation { font-family: var(--display); font-size: 1.3rem; letter-spacing: 0; text-transform: none; gap: 0 1.6rem; }
.c-text-sections { padding: 1rem var(--gx); max-width: 40rem; margin-inline: auto; }
.c-text-sections:empty { padding: 0; }
.c-text-sections:has([data-kind="contact"]) { max-width: none; }
.c-text-sections:has([data-kind="contact"]) > .c-text-section { max-width: 40rem; margin-inline: auto; }
.c-text-sections > .c-text-section[data-kind="contact"] { max-width: 76rem; display: grid; gap: 2rem; align-items: center; }
.c-contact-photo { margin: 0; opacity: 1; transform: none; }
.c-contact-photo img { display: block; width: auto; height: auto; max-width: 100%; max-height: 70svh; margin-inline: auto; object-fit: contain; opacity: 1; }
.c-contact-details { min-width: 0; max-width: 40rem; }
.c-contact-details .c-text-body { margin-block: .75rem; }
.c-contact-details a { display: flex; align-items: center; min-height: 44px; text-decoration: underline; text-underline-offset: .2em; }
@media (--sideways) {
  .c-text-section[data-kind="contact"]:has(.c-contact-photo):has(.c-contact-details) { grid-template-columns: minmax(0, 1.4fr) minmax(0, 1fr); }
}
.c-text-section { margin-block: 2rem; }
.c-text-section h2, .c-text-section dt { font-family: var(--display); font-size: 1.5rem; font-weight: 500; line-height: 1.2; margin: 2rem 0 .75rem; }
.c-answer { margin: .5rem 0 2rem; }
.c-year-row { display: grid; grid-template-columns: 7.5rem minmax(0, 1fr); }
.c-year-rest { white-space: pre-wrap; }
.c-text-section ul { list-style: none; padding: 0; }
.c-text-section li { margin: 0; }
.c-text-section li a { display: flex; align-items: center; min-height: 44px; text-decoration: underline; text-underline-offset: .2em; }
.c-navigation { display: flex; flex-wrap: wrap; gap: .25rem 1.4rem; font-size: .8125rem; letter-spacing: .12em; text-transform: uppercase; color: var(--muted); }
.c-navigation a { display: flex; align-items: center; min-height: 44px; }
.c-navigation [aria-current] { color: var(--ink); text-decoration: underline; text-underline-offset: .3em; }
.c-contact-page .c-details { margin: 0; white-space: pre-wrap; }
.c-contact-page .c-details dt { font-weight: bold; margin-top: 1rem; }
.c-contact-page .c-details dd { margin: .35rem 0 1rem; }
@media (--tablet) {
  .c-track .g-photo img { max-height: 48svh; }
}
@media (--sideways) {
  .c-track .g-photo img { max-height: 78svh; }
  .c-track:nth-of-type(even) .g-stage { grid-template-columns: minmax(14rem, 1fr) minmax(0, 1.4fr); }
  .c-track:nth-of-type(even) .g-photo { order: 2; }
}
@media (--laptop) {
  .c-track:nth-of-type(even) .g-stage { grid-template-columns: minmax(18rem, 1fr) minmax(0, 1.6fr); }
  .c-track:nth-of-type(even) .g-words { padding-left: 0; border-left: 0; padding-right: 2rem; border-right: 1px solid var(--line); }
}
@media (--sideways) and (max-height: 500px) {
  .c-page .c-track { min-height: 100svh; }
  .c-page .c-track .g-stage { position: static; grid-template-columns: minmax(0, 1fr) minmax(0, 1.4fr); gap: 1.5rem; padding-block: 1rem; }
  .c-page .c-track:nth-of-type(even) .g-stage { grid-template-columns: minmax(0, 1.4fr) minmax(0, 1fr); }
  .c-track .g-photo img { max-height: calc(100svh - 2rem); }
  .c-track .g-words { font-size: 15px; line-height: 1.4; }
  .c-track .g-words h2 { font-size: 1.5rem; }
}
`;
export default contentStyles;
