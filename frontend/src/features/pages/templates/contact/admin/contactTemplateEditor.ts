import { DEFAULT_CONTACT_TEMPLATE_CONTENT, normalizeContactTemplateContent } from '../content';

function asInputValue(el: Element | null): string {
	if (!el) return '';
	if ('value' in el) return String((el as HTMLInputElement | HTMLTextAreaElement).value ?? '');
	return '';
}

function shouldReadField(el: Element): boolean {
	return !(el instanceof HTMLInputElement && el.type === 'radio') || el.checked;
}

export function initContactTemplateEditor(root: ParentNode | null = document): void {
	const editor = root?.querySelector?.('[data-contact-template-editor]') as HTMLElement | null;
	if (!editor) return;

	const hidden = editor.querySelector('#contentJson') as HTMLTextAreaElement | null;
	if (!hidden) return;

	const form = editor.closest('form');

	const sync = () => {
		const next = { ...DEFAULT_CONTACT_TEMPLATE_CONTENT } as Record<string, unknown>;

		Array.from(form?.querySelectorAll('[data-contact-template-field]') ?? editor.querySelectorAll('[data-contact-template-field]')).forEach((field) => {
			const key = String((field as HTMLElement).dataset.contactTemplateField || '');
			if (!key) return;
			if (!shouldReadField(field)) return;
			next[key] = asInputValue(field);
		});

		hidden.value = JSON.stringify(normalizeContactTemplateContent(next), null, 2);
	};

	editor.addEventListener('input', sync);
	editor.addEventListener('change', sync);
	form?.addEventListener('input', sync);
	form?.addEventListener('change', sync);
	form?.addEventListener('submit', sync);
	sync();
}
