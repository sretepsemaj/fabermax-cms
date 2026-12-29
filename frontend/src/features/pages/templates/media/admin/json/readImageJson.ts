import { asInputValue } from './imageDom';

/** The saved document is the starting point. Only replace fields with controls. */
export function readImageJson(editor: HTMLElement) {
	const saved = JSON.parse(editor.querySelector<HTMLTextAreaElement>('#contentJson')!.defaultValue);
	const links = Array.from(editor.querySelectorAll('[data-header-link]'), row => ({
		label: asInputValue(row.querySelector('[data-header-link-label]')),
		href: asInputValue(row.querySelector('[data-header-link-address]')),
	}));
	const opensAs = editor.querySelector<HTMLSelectElement>('[data-opens-as]')!;
	return {
		...saved,
		...(opensAs.value === 'grid' || opensAs.dataset.saved === 'true' ? {opens_as: opensAs.value} : {}),
		show_page_header: editor.querySelector<HTMLInputElement>('[data-image-header-toggle] input[type="checkbox"]')!.checked,
		page_header: {
			...saved.page_header,
			heading: asInputValue(editor.querySelector('[data-image-header-field="heading"]')),
			intro: asInputValue(editor.querySelector('[data-image-header-field="intro"]')),
			...(links.length || saved.page_header?.links ? {links} : {}),
		},
	};
}
