import { readContactJson } from './readContactJson';

export function writeContactJson(editor: HTMLElement, list: HTMLElement, hidden: HTMLTextAreaElement): void {
	hidden.value = JSON.stringify(readContactJson(editor, list), null, 2);
}
