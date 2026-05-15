import { initAddContactSectionButton, initRemoveContactSectionButtons, renumberContactSections } from './json/contactSectionsEditor';
import { writeContactJson } from './json/writeContactJson';

export function initContactTemplateEditor(root: ParentNode | null = document): void {
	const editor = root?.querySelector?.('[data-contact-template-editor]') as HTMLElement | null;
	if (!editor) return;

	const list = editor.querySelector('[data-contact-section-list]') as HTMLElement | null;
	const hidden = editor.querySelector('#contentJson') as HTMLTextAreaElement | null;
	const addButton = editor.querySelector('[data-add-contact-section]') as HTMLButtonElement | null;
	const template = editor.querySelector('template[data-contact-section-template]') as HTMLTemplateElement | null;
	if (!list || !hidden || !addButton || !template) return;

	const form = editor.closest('form');
	const sync = () => writeContactJson(editor, list, hidden);

	editor.addEventListener('input', sync);
	editor.addEventListener('change', sync);
	list.addEventListener('input', sync);
	list.addEventListener('change', sync);
	initRemoveContactSectionButtons(list, sync);
	initAddContactSectionButton(list, addButton, template, sync);

	form?.addEventListener('submit', sync);
	renumberContactSections(list);
	sync();
}
