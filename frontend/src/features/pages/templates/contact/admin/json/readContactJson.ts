import { DEFAULT_CONTACT_SECTION, normalizeContactTemplateContent } from '../../schema/content';

import { asInputValue, fieldValue } from './contactDom';

function getSectionLayoutVariant(sectionEl: Element): string {
	const checkedRadio = sectionEl.querySelector('input[type="radio"][name$="-layout_variant"]:checked');
	return asInputValue(checkedRadio).trim();
}

function readPageHeader(editor: HTMLElement): Record<string, unknown> {
	const header: Record<string, unknown> = {};
	Array.from(editor.querySelectorAll('[data-contact-header-field]')).forEach((field) => {
		const key = String((field as HTMLElement).dataset.contactHeaderField || '');
		if (!key) return;
		header[key] = asInputValue(field);
	});
	return header;
}

function readShowPageHeader(editor: HTMLElement): boolean {
	const toggle = editor.querySelector('[data-contact-header-toggle] input[type="checkbox"]') as HTMLInputElement | null;
	return Boolean(toggle?.checked);
}

function readSections(list: HTMLElement): Array<Record<string, unknown>> {
	return Array.from(list.querySelectorAll('[data-contact-section]')).map((sectionEl) => {
		const next = { ...DEFAULT_CONTACT_SECTION } as Record<string, unknown>;

		Array.from(sectionEl.querySelectorAll('[data-contact-section-field]')).forEach((field) => {
			const key = String((field as HTMLElement).dataset.contactSectionField || '');
			if (!key) return;
			if (!(field instanceof HTMLInputElement || field instanceof HTMLTextAreaElement || field instanceof HTMLSelectElement)) return;
			next[key] = fieldValue(field);
		});

		next.type = 'contact';
		next.layout_variant = getSectionLayoutVariant(sectionEl) || DEFAULT_CONTACT_SECTION.layout_variant;
		next.show_card_header = DEFAULT_CONTACT_SECTION.show_card_header;
		return next;
	});
}

export function readContactJson(editor: HTMLElement, list: HTMLElement) {
	return normalizeContactTemplateContent({
		show_page_header: readShowPageHeader(editor),
		page_header: readPageHeader(editor),
		sections: readSections(list),
	});
}
