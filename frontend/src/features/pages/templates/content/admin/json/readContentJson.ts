import { DEFAULT_CONTENT_SECTION, normalizeContentTemplateContent } from '../../schema/content';

import { asInputValue, fieldValue } from './contentDom';

function getSectionLayoutVariant(sectionEl: Element): string {
	const checkedRadio = sectionEl.querySelector('input[type="radio"][name$="-layout_variant"]:checked');
	return asInputValue(checkedRadio).trim();
}

function readPageHeader(editor: HTMLElement): Record<string, unknown> {
	const header: Record<string, unknown> = {};
	Array.from(editor.querySelectorAll('[data-content-header-field]')).forEach((field) => {
		const key = String((field as HTMLElement).dataset.contentHeaderField || '');
		if (!key) return;
		header[key] = asInputValue(field);
	});
	return header;
}

function readShowPageHeader(editor: HTMLElement): boolean {
	const toggle = editor.querySelector('[data-content-header-toggle] input[type="checkbox"]') as HTMLInputElement | null;
	return Boolean(toggle?.checked);
}

function readSections(list: HTMLElement): Array<Record<string, unknown>> {
	return Array.from(list.querySelectorAll('[data-content-section]')).map((sectionEl) => {
		const next = { ...DEFAULT_CONTENT_SECTION } as Record<string, unknown>;

		Array.from(sectionEl.querySelectorAll('[data-content-section-field]')).forEach((field) => {
			const key = String((field as HTMLElement).dataset.contentSectionField || '');
			if (!key) return;
			if (!(field instanceof HTMLInputElement || field instanceof HTMLTextAreaElement || field instanceof HTMLSelectElement)) return;
			next[key] = fieldValue(field);
		});

		next.type = 'content';
		next.layout_variant = getSectionLayoutVariant(sectionEl) || DEFAULT_CONTENT_SECTION.layout_variant;
		next.image_path = asInputValue(sectionEl.querySelector('input[type="hidden"][name$="-image_path"]'));
		return next;
	});
}

export function readContentJson(editor: HTMLElement, list: HTMLElement) {
	return normalizeContentTemplateContent({
		show_page_header: readShowPageHeader(editor),
		page_header: readPageHeader(editor),
		sections: readSections(list),
	});
}
