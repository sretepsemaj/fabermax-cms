import { DEFAULT_IMAGE_TEMPLATE_CONTENT, normalizeImageTemplateContent } from '../content';

function asInputValue(el: Element | null): string {
	if (!el) return '';
	if ('value' in el) return String((el as HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement).value ?? '');
	return '';
}

function asChecked(el: Element | null): boolean {
	const input = el instanceof HTMLInputElement ? el : el?.querySelector('input[type="checkbox"]');
	return input instanceof HTMLInputElement ? input.checked : false;
}

function setPath(target: Record<string, any>, path: string, value: unknown): void {
	const parts = path.split('.');
	let cursor = target;

	parts.slice(0, -1).forEach((part) => {
		if (!cursor[part] || typeof cursor[part] !== 'object') cursor[part] = {};
		cursor = cursor[part];
	});

	cursor[parts[parts.length - 1]] = value;
}

function fieldValue(el: Element): unknown {
	const path = String((el as HTMLElement).dataset.imageTemplateField || '');

	if (path === 'display.show_filters' || path === 'display.show_title' || path === 'display.show_description' || path === 'display.show_price') {
		return asChecked(el);
	}

	if (path === 'display.columns' || path === 'limit') {
		return Number(asInputValue(el));
	}

	return asInputValue(el);
}

export function initImageTemplateEditor(root: ParentNode | null = document): void {
	const editor = root?.querySelector?.('[data-image-template-editor]') as HTMLElement | null;
	if (!editor) return;

	const hidden = editor.querySelector('#contentJson') as HTMLTextAreaElement | null;
	if (!hidden) return;
	const form = editor.closest('form');

	const sync = () => {
		const next = structuredClone(DEFAULT_IMAGE_TEMPLATE_CONTENT) as Record<string, any>;

		Array.from(form?.querySelectorAll('[data-image-template-field]') ?? editor.querySelectorAll('[data-image-template-field]')).forEach((field) => {
			const path = String((field as HTMLElement).dataset.imageTemplateField || '');
			if (!path) return;
			setPath(next, path, fieldValue(field));
		});

		hidden.value = JSON.stringify(normalizeImageTemplateContent(next), null, 2);
	};

	editor.addEventListener('input', sync);
	editor.addEventListener('change', sync);
	form?.addEventListener('input', sync);
	form?.addEventListener('change', sync);
	form?.addEventListener('submit', sync);
	sync();
}
