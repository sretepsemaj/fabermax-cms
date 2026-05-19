export function renumberContentSections(list: HTMLElement): void {
	const titleTemplate = list.closest('[data-content-section-title-template]') instanceof HTMLElement
		? list.closest('[data-content-section-title-template]')?.dataset.contentSectionTitleTemplate
		: '';

	Array.from(list.querySelectorAll('[data-content-section]')).forEach((sectionEl, index) => {
		const title = sectionEl.querySelector('[data-content-section-title]');
		if (title) title.textContent = String(titleTemplate || 'Content section {number}').replace('{number}', String(index + 1));

		const imagePathInput = sectionEl.querySelector('input[type="hidden"][name$="-image_path"]');
		if (imagePathInput instanceof HTMLInputElement) {
			imagePathInput.name = `content-section-${index}-image_path`;
		}

		Array.from(sectionEl.querySelectorAll('input[type="radio"][name$="-layout_variant"]')).forEach((inputEl) => {
			if (!(inputEl instanceof HTMLInputElement)) return;
			inputEl.name = `content-section-${index}-layout_variant`;
		});
	});
}

export function initAddContentSectionButton(
	list: HTMLElement,
	addButton: HTMLButtonElement,
	template: HTMLTemplateElement,
	onChange: () => void,
): void {
	addButton.addEventListener('click', () => {
		list.appendChild(template.content.cloneNode(true));
		const lastSection = list.querySelector('[data-content-section]:last-child');
		const initPickers = (window as any).initImagePathPickers as ((root?: ParentNode | null) => void) | undefined;
		if (typeof initPickers === 'function') {
			initPickers(lastSection ?? list);
		}

		renumberContentSections(list);
		onChange();
	});
}

export function initRemoveContentSectionButtons(list: HTMLElement, onChange: () => void): void {
	list.addEventListener('click', (event) => {
		const target = event.target;
		if (!(target instanceof HTMLElement)) return;
		if (!target.hasAttribute('data-remove-content-section')) return;

		target.closest('[data-content-section]')?.remove();
		renumberContentSections(list);
		onChange();
	});
}
