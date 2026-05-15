import { readHomeJson } from './readHomeJson';

export function writeHomeJson(editor: HTMLElement, list: HTMLElement, hidden: HTMLTextAreaElement): void {
	hidden.value = JSON.stringify(readHomeJson(editor, list), null, 2);
}
