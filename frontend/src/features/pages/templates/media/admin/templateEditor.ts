import { initImageLinksEditor } from './json/imageLinksEditor';
import { writeImageJson } from './json/writeImageJson';

export function initImageTemplateEditor(root: ParentNode | null = document): void {
	const editor = root?.querySelector?.('[data-image-template-editor]') as HTMLElement | null;
	if (!editor) return;

	const hidden = editor.querySelector('#contentJson') as HTMLTextAreaElement | null;
	if (!hidden) return;

	const form = editor.closest('form');
	const sync = () => writeImageJson(editor, hidden);

	editor.addEventListener('input', sync);
	editor.addEventListener('change', sync);
	form?.addEventListener('input', sync);
	form?.addEventListener('change', sync);
	form?.addEventListener('submit', sync);
	editor.addEventListener('click', event => {
		const target = event.target instanceof Element ? event.target : null;
		if (target?.closest('[data-add-header-link]')) {
			const template = editor.querySelector<HTMLTemplateElement>('[data-header-link-template]');
			if (template) editor.querySelector('[data-header-link-rows]')?.append(template.content.cloneNode(true));
			sync();
		}
		if (target?.closest('[data-remove-header-link]')) {
			target.closest('[data-header-link]')?.remove();
			sync();
		}
	});
	initImageLinksEditor(editor, sync);
	sync();
}
