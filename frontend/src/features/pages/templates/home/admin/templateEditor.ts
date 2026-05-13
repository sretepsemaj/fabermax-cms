import { initAddHomeSectionButton, initRemoveHomeSectionButtons, renumberHomeSections } from './json/homeSectionsEditor';
import { writeHomeContent } from './json/writeHomeContent';

export function initHomeTemplateEditor(root: ParentNode | null = document): void {
	const editor = root?.querySelector?.('[data-home-template-editor]') as HTMLElement | null;
	if (!editor) return;

	const list = editor.querySelector('[data-home-section-list]') as HTMLElement | null;
	const hidden = editor.querySelector('#contentJson') as HTMLTextAreaElement | null;
	const addButton = editor.querySelector('[data-add-home-section]') as HTMLButtonElement | null;
	const template = editor.querySelector('template[data-home-section-template]') as HTMLTemplateElement | null;
	if (!list || !hidden || !addButton || !template) return;

	const form = editor.closest('form');
	const sync = () => writeHomeContent(editor, list, hidden);

	editor.addEventListener('input', sync);
	editor.addEventListener('change', sync);
	list.addEventListener('input', sync);
	list.addEventListener('change', sync);
	initRemoveHomeSectionButtons(list, sync);
	initAddHomeSectionButton(list, addButton, template, sync);

	form?.addEventListener('submit', sync);
	renumberHomeSections(list);
	sync();
}
