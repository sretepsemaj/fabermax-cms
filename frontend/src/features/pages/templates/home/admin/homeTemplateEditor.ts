import { DEFAULT_HOME_TEMPLATE_CONTENT, normalizeHomeTemplateContent } from '../content';

function asInputValue(el: Element | null): string {
	if (!el) return '';
	if ('value' in el) return String((el as HTMLInputElement | HTMLTextAreaElement).value ?? '');
	return '';
}

function fieldValue(el: Element): string {
	return asInputValue(el);
}

function shouldReadField(el: Element): boolean {
	return !(el instanceof HTMLInputElement && el.type === 'radio') || el.checked;
}

export function initHomeTemplateEditor(root: ParentNode | null = document): void {
	const editor = root?.querySelector?.('[data-home-template-editor]') as HTMLElement | null;
	if (!editor) return;

	const hidden = editor.querySelector('#contentJson') as HTMLTextAreaElement | null;
	if (!hidden) return;

	const form = editor.closest('form');

	const sync = () => {
		const next = { ...DEFAULT_HOME_TEMPLATE_CONTENT } as Record<string, unknown>;

		Array.from(form?.querySelectorAll('[data-home-template-field]') ?? editor.querySelectorAll('[data-home-template-field]')).forEach((field) => {
			const key = String((field as HTMLElement).dataset.homeTemplateField || '');
			if (!key) return;
			if (!shouldReadField(field)) return;
			next[key] = fieldValue(field);
		});

		hidden.value = JSON.stringify(normalizeHomeTemplateContent(next), null, 2);
	};

	editor.addEventListener('input', sync);
	editor.addEventListener('change', sync);
	form?.addEventListener('input', sync);
	form?.addEventListener('change', sync);
	form?.addEventListener('submit', sync);
	sync();
}
