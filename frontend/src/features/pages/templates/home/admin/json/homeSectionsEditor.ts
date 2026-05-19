export function renumberHomeSections(list: HTMLElement): void {
	const titleTemplate = list.closest('[data-home-section-title-template]') instanceof HTMLElement
		? list.closest('[data-home-section-title-template]')?.dataset.homeSectionTitleTemplate
		: '';

	Array.from(list.querySelectorAll('[data-home-section]')).forEach((sectionEl, index) => {
		const title = sectionEl.querySelector('[data-home-section-title]');
		if (title) title.textContent = String(titleTemplate || 'Home section {number}').replace('{number}', String(index + 1));

		const imagePathInput = sectionEl.querySelector('input[type="hidden"][name$="-image_path"]');
		if (imagePathInput instanceof HTMLInputElement) {
			imagePathInput.name = `home-section-${index}-image_path`;
		}

		Array.from(sectionEl.querySelectorAll('input[type="radio"][name$="-layout_variant"]')).forEach((inputEl) => {
			if (!(inputEl instanceof HTMLInputElement)) return;
			inputEl.name = `home-section-${index}-layout_variant`;
		});
	});
}

export function initAddHomeSectionButton(
	list: HTMLElement,
	addButton: HTMLButtonElement,
	template: HTMLTemplateElement,
	onChange: () => void,
): void {
	addButton.addEventListener('click', () => {
		list.appendChild(template.content.cloneNode(true));
		const lastSection = list.querySelector('[data-home-section]:last-child');
		const initPickers = (window as any).initImagePathPickers as ((root?: ParentNode | null) => void) | undefined;
		if (typeof initPickers === 'function') {
			initPickers(lastSection ?? list);
		}

		renumberHomeSections(list);
		onChange();
	});
}

export function initRemoveHomeSectionButtons(list: HTMLElement, onChange: () => void): void {
	list.addEventListener('click', (event) => {
		const target = event.target;
		if (!(target instanceof HTMLElement)) return;
		if (!target.hasAttribute('data-remove-home-section')) return;

		target.closest('[data-home-section]')?.remove();
		renumberHomeSections(list);
		onChange();
	});
}
