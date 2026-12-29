// Group drawable templates by purpose.
import { escapeHtml } from './fields';
import { registryData } from './read';
import { refreshPictureLimit } from './pictureLimit';
import { sectionDraws } from '../../../../../designs/picture-first/draws';
import { refreshHomeChoices } from './drawPolicy';

export type TemplateCard = {
	label?: string;
	description?: string;
	job?: string;
	page_kinds?: string[];
	use_when?: string;
	scene?: boolean;
};

export type PickerChoice = { type: string; layout: string };

const JOBS: [string, string][] = [
	['opening', 'Opening'], ['showcase', 'Showcase'], ['story', 'Story'],
	['proof', 'Proof'], ['information', 'Information'], ['next_step', 'Next step'],
];
function select(editor: HTMLElement, attribute: string): HTMLSelectElement | null {
	return editor.querySelector<HTMLSelectElement>(`[data-section-picker-card] [${attribute}]`);
}

function option(value: string, label: string): string {
	return `<option value="${escapeHtml(value)}">${escapeHtml(label)}</option>`;
}

/** Fills the template choice for this page, keeping the one chosen when it is still offered. */
export function renderPicker(editor: HTMLElement, cards: Record<string, TemplateCard>): void {
	const choice = select(editor, 'data-template-select');
	if (!choice || !Object.keys(cards).length) return;
	const template = editor.dataset.sectionTemplate || 'content';
	const templates = Object.entries(cards).filter(([key]) => sectionDraws(template, 'slot_section', key));
	const scenes = templates.filter(([, card]) => card.scene).map(([key, card]) => option(`slot:${key}`, card.label || key));
	const groups = [scenes.length ? `<optgroup label="Scenes">${scenes.join('')}</optgroup>` : ''];
	groups.push(...JOBS.map(([job, name]) => {
		const options = templates.filter(([, card]) => card.job === job && !card.scene).map(([key, card]) => option(`slot:${key}`, card.label || key));
		return options.length ? `<optgroup label="${name}">${options.join('')}</optgroup>` : '';
	}));
	groups.push(...Object.values(registryData(editor)).filter(entry => entry.type !== 'slot_section' && sectionDraws(template, entry.type, entry.defaultLayout)).map(entry => option(`type:${entry.type}`, entry.label)));
	const previous = choice.value;
	choice.innerHTML = groups.join('');
	if (Array.from(choice.options).some((item) => item.value === previous)) choice.value = previous;
	updatePickerDetails(editor, cards);
}

/** Show what the chosen template is for. */
export function updatePickerDetails(editor: HTMLElement, cards: Record<string, TemplateCard>): void {
	const value = select(editor, 'data-template-select')?.value ?? '';
	const card = value.startsWith('slot:') ? cards[value.slice(5)] : undefined;
	refreshPictureLimit(editor);
	refreshHomeChoices(editor);
	const info = editor.querySelector<HTMLElement>('[data-section-picker-card] [data-template-info]');
	if (!info) return;
	if (card) {
		info.innerHTML = `<p>${escapeHtml(card.description || '')}</p>${card.use_when ? `<p class="text-[var(--site-color-text-muted)]">Use it for ${escapeHtml(card.use_when)}.</p>` : ''}`;
	} else {
		const entry = value.startsWith('type:') ? registryData(editor)[value.slice(5)] : undefined;
		info.innerHTML = entry ? `<p>${escapeHtml(entry.description)}</p>` : '';
	}
}

/** Resolve the selected template or supported typed section. */
export function pickerChoice(editor: HTMLElement): PickerChoice | null {
	const value = select(editor, 'data-template-select')?.value ?? '';
	if (value.startsWith('slot:')) return { type: 'slot_section', layout: value.slice(5) };
	if (value.startsWith('type:')) {
		const entry = registryData(editor)[value.slice(5)];
		return entry ? { type: entry.type, layout: entry.defaultLayout } : null;
	}
	return null;
}
