import { initAddContentSectionButton, initRemoveContentSectionButtons, renumberContentSections } from './json/contentSectionsEditor';
import { writeContentJson } from './json/writeContentJson';

export function initContentTemplateEditor(root: ParentNode | null = document): void {
	const editor = root?.querySelector?.('[data-content-template-editor]') as HTMLElement | null;
	if (!editor) return;

	const list = editor.querySelector('[data-content-section-list]') as HTMLElement | null;
	const hidden = editor.querySelector('#contentJson') as HTMLTextAreaElement | null;
	const addButton = editor.querySelector('[data-add-content-section]') as HTMLButtonElement | null;
	const template = editor.querySelector('template[data-content-section-template]') as HTMLTemplateElement | null;
	if (!list || !hidden || !addButton || !template) return;

	const form = editor.closest('form');
	const sync = () => writeContentJson(editor, list, hidden);

	editor.addEventListener('input', sync);
	editor.addEventListener('change', sync);
	list.addEventListener('input', sync);
	list.addEventListener('change', sync);
	initRemoveContentSectionButtons(list, sync);
	initAddContentSectionButton(list, addButton, template, sync);

	form?.addEventListener('submit', sync);
	renumberContentSections(list);
	sync();
}
