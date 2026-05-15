import { readContentJson } from './readContentJson';

export function writeContentJson(editor: HTMLElement, list: HTMLElement, hidden: HTMLTextAreaElement): void {
	hidden.value = JSON.stringify(readContentJson(editor, list), null, 2);
}
