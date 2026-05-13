import { readHomeContent } from './readHomeContent';

export function writeHomeContent(editor: HTMLElement, list: HTMLElement, hidden: HTMLTextAreaElement): void {
	hidden.value = JSON.stringify(readHomeContent(editor, list), null, 2);
}
