/** Category-only normal-flow fallback and progressively enhanced stack.
 * @clause DES-MOT-1, DES-SCR-1
 */
export default `
[data-gallery-stage] { position: relative; }
[data-gallery-layer].g-stage { position: relative; height: auto; min-height: 0; padding-block: 1.5rem; }
[data-gallery-layer] .g-photo, [data-gallery-layer] .g-words { opacity: 1; transform: none; }
@media (prefers-reduced-motion: no-preference) {
  .gallery-motion { height: calc(var(--steps) * 100svh); }
  .gallery-motion [data-gallery-stage] { position: sticky; top: 0; height: 100svh; }
  .gallery-motion [data-gallery-layer] { position: absolute; inset: 0; height: 100%; width: 100%; }
  .gallery-motion .g-photo { opacity: var(--pic, 1); }
  .gallery-motion .g-words { opacity: var(--words, 1); }
}
@media (prefers-reduced-motion: reduce) {
  [data-gallery-track] { height: auto !important; }
  [data-gallery-stage], [data-gallery-layer].g-stage { position: relative !important; height: auto !important; }
}
`;
