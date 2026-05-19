export function renumberContactSections(list: HTMLElement): void {
	const titleTemplate = list.closest('[data-contact-section-title-template]') instanceof HTMLElement
		? list.closest('[data-contact-section-title-template]')?.dataset.contactSectionTitleTemplate
		: '';

	Array.from(list.querySelectorAll('[data-contact-section]')).forEach((sectionEl, index) => {
		const title = sectionEl.querySelector('[data-contact-section-title]');
		if (title) title.textContent = String(titleTemplate || 'Contact section {number}').replace('{number}', String(index + 1));

		Array.from(sectionEl.querySelectorAll('input[type="radio"][name$="-layout_variant"]')).forEach((inputEl) => {
			if (!(inputEl instanceof HTMLInputElement)) return;
			inputEl.name = `contact-section-${index}-layout_variant`;
		});
	});
}

export function initAddContactSectionButton(
	list: HTMLElement,
	addButton: HTMLButtonElement,
	template: HTMLTemplateElement,
	onChange: () => void,
): void {
	addButton.addEventListener('click', () => {
		list.appendChild(template.content.cloneNode(true));
		renumberContactSections(list);
		onChange();
	});
}

export function initRemoveContactSectionButtons(list: HTMLElement, onChange: () => void): void {
	list.addEventListener('click', (event) => {
		const target = event.target;
		if (!(target instanceof HTMLElement)) return;
		if (!target.hasAttribute('data-remove-contact-section')) return;

		target.closest('[data-contact-section]')?.remove();
		renumberContactSections(list);
		onChange();
	});
}
