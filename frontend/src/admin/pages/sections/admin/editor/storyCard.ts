/** The supported Story layout has one list-item bar and four named parts. @clause DES-CRD-1 */
export const storyLayout = 'slot_section.feature_split';

export function storyPart(name: string, fields: string): string {
	return fields ? `<section class="grid min-w-0 gap-3" data-story-part><h3 class="text-lg font-semibold">${name}</h3>${fields}</section>` : '';
}

/** Also runs when another slot card changes to Story. Keep its move/delete controls and identity. */
export function arrangeStoryBar(card: HTMLElement): void {
	const item = card.closest<HTMLElement>('[data-page-section]');
	const panel = item?.querySelector('[data-section-summary-panel]');
	const actions = panel?.querySelector('[data-section-delete]')?.parentElement;
	if (!item || !panel || !actions || panel.querySelector('[data-story-toggle]')) return;
	card.dataset.sectionLayout = item.dataset.sectionLayout = storyLayout;
	card.querySelector('[data-section-layout-select]')?.closest('[data-section-editor-card] > div')?.remove();

	// The disclosure is a real button; the form, its headings and move buttons are its siblings.
	const toggle = document.createElement('button');
	toggle.type = 'button';
	toggle.className = 'text-left text-sm font-semibold';
	toggle.dataset.storyToggle = '';
	toggle.setAttribute('aria-expanded', String(item.dataset.active === 'true'));
	toggle.innerHTML = '<span class="section-arrow" aria-hidden="true">▸</span> <span data-section-number></span>. <span data-section-label>Story: photo and words</span>';
	item.removeAttribute('role');
	item.removeAttribute('tabindex');
	item.removeAttribute('aria-expanded');
	panel.className = 'flex flex-wrap items-center justify-between gap-3';
	panel.replaceChildren(toggle, actions);
}
