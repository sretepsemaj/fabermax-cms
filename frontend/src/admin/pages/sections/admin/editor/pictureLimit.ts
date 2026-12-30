import { countPictureSections, pictureChoice } from '../../core/pictureSections';
import { readSections } from './read';

export const pictureLimitNote = 'This page already has four picture sections';
export const hasPictureLimit = (editor: HTMLElement) => editor.dataset.pictureLimit === 'true';
export const pictureCapacityFull = (editor: HTMLElement) => hasPictureLimit(editor) && countPictureSections(readSections(editor)) >= 4;

function note(parent: Element, full: boolean): void {
	let message = parent.querySelector<HTMLElement>(':scope > [data-picture-limit-note]');
	if (!message && full) {
		message = document.createElement('p');
		message.dataset.pictureLimitNote = '';
		message.setAttribute('role', 'status');
		message.textContent = pictureLimitNote;
		parent.append(message);
	}
	if (message) message.hidden = !full;
}

/** Recompute after every editor operation, including template insertion and undo. */
export function refreshPictureLimit(editor: HTMLElement): void {
	if (!hasPictureLimit(editor)) return;
	const full = pictureCapacityFull(editor);
	const picker = editor.querySelector('[data-section-picker-card]');
	if (picker) {
		picker.querySelectorAll<HTMLOptionElement>('[data-template-select] option').forEach(option => {
			const [kind, value] = option.value.split(':');
			option.disabled = full && pictureChoice(kind === 'slot' ? 'slot_section' : value, value);
		});
		const selected = picker.querySelector<HTMLSelectElement>('[data-template-select]')?.selectedOptions[0];
		const add = picker.querySelector<HTMLButtonElement>('[data-add-page-section]');
		if (add) add.disabled = !!selected?.disabled;
		note(picker, full);
	}
	editor.querySelectorAll<HTMLElement>('[data-section-editor-card]').forEach(card => {
		const layout = card.querySelector<HTMLSelectElement>('[data-section-layout-select]')?.value || card.dataset.sectionLayout;
		if (layout !== 'slot_section.picture_scenes') return;
		const list = card.querySelector('[data-slot-value="sections"][data-slot-kind="list"]');
		const add = list?.querySelector<HTMLButtonElement>(':scope > [data-slot-list-action="add"]');
		if (add) add.disabled = full;
		if (list) note(list, full);
	});
}

/** Counts the proposed whole page, not just the picker or one scene container. */
export function pictureIncreaseAllowed(editor: HTMLElement, previous: Record<string, any>[], next: Record<string, any>[]): boolean {
	return !hasPictureLimit(editor) || countPictureSections(next) <= Math.max(4, countPictureSections(previous));
}
