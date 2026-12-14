const escape = (value: string) => value.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);

/** A separate flow row never covers the heading, menu or paintings.
 * Included only on pages that actually offer a view switch.
 * @clause DES-GAL-4
 */
export const viewSwitchStyles = `
.g-view-row { padding-inline: var(--gx); }
.g-view { display: flex; align-items: center; justify-content: center; width: 44px; height: 44px; color: inherit; }
.g-view svg { display: block; width: 20px; height: 20px; fill: currentColor; }
.g-view:focus-visible { outline: 2px solid currentColor; outline-offset: 2px; }
`;

/** No script or visible word; names and tooltips are the same in both views.
 * @clause DES-GAL-4
 */
export function renderViewSwitch(path: string, all: boolean): string {
  const label = all ? 'View all pictures' : 'Back to the gallery';
  const squares = all ? '<rect x="1" y="1" width="7" height="7"/><rect x="12" y="1" width="7" height="7"/><rect x="1" y="12" width="7" height="7"/><rect x="12" y="12" width="7" height="7"/>' : '<rect x="1" y="1" width="18" height="18"/>';
  return `<div class="g-view-row"><a class="g-view" href="${escape(path)}" aria-label="${label}" title="${label}"><svg viewBox="0 0 20 20" aria-hidden="true" focusable="false">${squares}</svg></a></div>`;
}
