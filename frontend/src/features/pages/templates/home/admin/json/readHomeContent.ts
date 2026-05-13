import { DEFAULT_HOME_HERO_SECTION, normalizeHomeTemplateContent } from '../../schema/content';

import { asInputValue, fieldValue } from './homeDom';

function getSectionLayoutVariant(sectionEl: Element): string {
	const checkedRadio = sectionEl.querySelector('input[type="radio"][name$="-layout_variant"]:checked');
	return asInputValue(checkedRadio).trim();
}

function readPageHeader(editor: HTMLElement): Record<string, unknown> {
	const header: Record<string, unknown> = {};
	Array.from(editor.querySelectorAll('[data-home-header-field]')).forEach((field) => {
		const key = String((field as HTMLElement).dataset.homeHeaderField || '');
		if (!key) return;
		header[key] = asInputValue(field);
	});
	return header;
}

function readShowPageHeader(editor: HTMLElement): boolean {
	const toggle = editor.querySelector('[data-home-header-toggle] input[type="checkbox"]') as HTMLInputElement | null;
	return Boolean(toggle?.checked);
}

function readSections(list: HTMLElement): Array<Record<string, unknown>> {
	return Array.from(list.querySelectorAll('[data-home-section]')).map((sectionEl) => {
		const next = { ...DEFAULT_HOME_HERO_SECTION } as Record<string, unknown>;

		Array.from(sectionEl.querySelectorAll('[data-home-section-field]')).forEach((field) => {
			const key = String((field as HTMLElement).dataset.homeSectionField || '');
			if (!key) return;
			if (!(field instanceof HTMLInputElement || field instanceof HTMLTextAreaElement || field instanceof HTMLSelectElement)) return;
			next[key] = fieldValue(field);
		});

		next.layout_variant = getSectionLayoutVariant(sectionEl) || DEFAULT_HOME_HERO_SECTION.layout_variant;
		next.image_path = asInputValue(sectionEl.querySelector('input[type="hidden"][name$="-image_path"]'));
		return next;
	});
}

export function readHomeContent(editor: HTMLElement, list: HTMLElement) {
	return normalizeHomeTemplateContent({
		show_page_header: readShowPageHeader(editor),
		page_header: readPageHeader(editor),
		sections: readSections(list),
	});
}
