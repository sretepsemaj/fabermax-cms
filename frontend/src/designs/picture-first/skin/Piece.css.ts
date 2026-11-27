/** Isolated picture page layout. @clause DES-PCE-3 */
export default `
.p-piece { display: grid; gap: 1rem; padding: 1rem var(--side); }
.p-photo { margin: 0; min-width: 0; display: flex; justify-content: center; align-items: center; }
.p-photo img { display: block; width: auto; height: auto; max-width: 100%; max-height: 52svh; object-fit: contain; }
.p-words { min-width: 0; text-align: center; overflow-wrap: anywhere; }
.p-words h1 { font-family: var(--display); font-weight: 500; font-size: 1.75rem; line-height: 1.1; margin: 0 0 0.5rem; }
.p-words p { margin: 0.25rem 0; color: var(--muted); }
.p-words nav { display: flex; gap: 1rem; justify-content: center; }
@media (--sideways) {
  .p-piece { grid-template-columns: minmax(0, 1.4fr) minmax(0, 1fr); align-items: center; gap: 2rem; }
  .p-photo img { max-height: calc(100svh - 8rem); }
  .p-words { text-align: left; }
  .p-words nav { justify-content: flex-start; }
}
`;
