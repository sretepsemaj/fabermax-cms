const escape = (value: string) => value.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);

/** Navigation-only drawing, emitted only by documents offering a switch.
 * Negative block margins pad the target without raising the nav text's line box.
 * @clause DES-GAL-4
 */
export const viewSwitchStyles = `
.s-nav:has(> .g-view) { align-items: center; }
.s-nav > .g-view { display: flex; flex: none; align-items: center; justify-content: center; width: 44px; height: 44px; margin-block: calc((1.55em - 44px) / 2); }
.g-view svg { display: block; width: 1em; height: 1em; }
.g-view:focus { outline: auto; }
`;

/** An ordinary nav anchor: no script or visible word; matching name and tooltip.
 * @clause DES-GAL-4
 */
export function renderViewSwitch(path: string, all: boolean): string {
  const label = all ? 'View all pictures' : 'Back to the gallery';
  const rect = (x: number, y: number, size: number) => `<rect x="${x}" y="${y}" width="${size}" height="${size}" fill="none" stroke="currentColor" stroke-width="1.5"/>`;
  const squares = all ? rect(1, 1, 7) + rect(12, 1, 7) + rect(1, 12, 7) + rect(12, 12, 7) : rect(1, 1, 18);
  return `<a class="g-view" href="${escape(path)}" aria-label="${label}" title="${label}"><svg viewBox="0 0 20 20" aria-hidden="true" focusable="false">${squares}</svg></a>`;
}
