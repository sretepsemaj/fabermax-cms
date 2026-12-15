import { DEFAULT_IMAGE_GALLERY_LINK, DEFAULT_IMAGE_TEMPLATE_CONTENT, normalizeImageTemplateContent } from '../../schema/content';

import { asInputValue, fieldValue, setPath } from './imageDom';
import { projectMedia } from '../../../../../../designs/picture-first/draws';

function readPageHeader(editor: HTMLElement): Record<string, unknown> {
	const header: Record<string, unknown> = {};
	Array.from(editor.querySelectorAll('[data-image-header-field]')).forEach((field) => {
		const key = String((field as HTMLElement).dataset.imageHeaderField || '');
		if (!key) return;
		header[key] = asInputValue(field);
	});
	if (editor.dataset.pictureFirst === 'true') {
		header.links = Array.from(editor.querySelectorAll('[data-header-link]')).map(row => ({
			label: asInputValue(row.querySelector('[data-header-link-label]')),
			href: asInputValue(row.querySelector('[data-header-link-address]')),
		}));
	}
	return header;
}

function readShowPageHeader(editor: HTMLElement): boolean {
	const toggle = editor.querySelector('[data-image-header-toggle] input[type="checkbox"]') as HTMLInputElement | null;
	return Boolean(toggle?.checked);
}

function readLinks(editor: HTMLElement): Array<Record<string, unknown>> {
	return Array.from(editor.querySelectorAll('[data-image-link]')).map((linkEl) => {
		const next: Record<string, unknown> = { ...DEFAULT_IMAGE_GALLERY_LINK };
		Array.from(linkEl.querySelectorAll('[data-image-link-field]')).forEach((field) => {
			const key = String((field as HTMLElement).dataset.imageLinkField || '');
			if (!key) return;
			next[key] = asInputValue(field);
		});
		return next;
	});
}

function readLayoutVariant(editor: HTMLElement): string {
	const checkedRadio = editor.querySelector('input[type="radio"][name="images-display-layout_variant"]:checked');
	return asInputValue(checkedRadio);
}

export function readImageJson(editor: HTMLElement) {
	const next = structuredClone(DEFAULT_IMAGE_TEMPLATE_CONTENT) as Record<string, any>;

	Array.from(editor.querySelectorAll('[data-image-template-field]')).forEach((field) => {
		const path = String((field as HTMLElement).dataset.imageTemplateField || '');
		if (!path) return;
		setPath(next, path, fieldValue(field));
	});

	const opensAs = editor.querySelector<HTMLSelectElement>('[data-opens-as]');
	if (opensAs && (opensAs.dataset.saved === 'true' || opensAs.value !== 'gallery')) next.opens_as = opensAs.value;
	next.show_page_header = readShowPageHeader(editor);
	next.page_header = readPageHeader(editor);
	next.display.layout_variant = readLayoutVariant(editor) || DEFAULT_IMAGE_TEMPLATE_CONTENT.display.layout_variant;
	next.links = readLinks(editor);

	return editor.dataset.pictureFirst === 'true' ? projectMedia(next) : normalizeImageTemplateContent(next);
}
