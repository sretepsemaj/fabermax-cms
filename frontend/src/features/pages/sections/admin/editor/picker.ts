// "Add a section": the choice of template, filled from the templates' cards, the ten
// scenes first (backend app/cms/scenes.py), the others grouped by job, all limited to
// those that suit this kind of page (page-builder.md, P2);
// "Show all" adds every template, the custom layout for operators, and the older
// kinds of section. Then the template's look, and what it is for.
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
	variants?: { key: string; label: string }[];
	scene?: boolean;
};

export type PickerChoice = { type: string; layout: string; variant?: string };

const JOBS: [string, string][] = [
	['opening', 'Opening'], ['showcase', 'Showcase'], ['story', 'Story'],
	['proof', 'Proof'], ['information', 'Information'], ['next_step', 'Next step'],
];
// Which of a card's page kinds suit each kind of page: an about page is a content page.
const FITS: Record<string, string[]> = { home: ['home'], content: ['content', 'about'], contact: ['contact'] };
const CUSTOM = 'slot_section.custom';

function select(editor: HTMLElement, attribute: string): HTMLSelectElement | null {
	return editor.querySelector<HTMLSelectElement>(`[data-section-picker-card] [${attribute}]`);
}

function option(value: string, label: string): string {
	return `<option value="${escapeHtml(value)}">${escapeHtml(label)}</option>`;
}

/** Fills the template choice for this page, keeping the one chosen when it is still offered. */
export function renderPicker(editor: HTMLElement, cards: Record<string, TemplateCard>, canEditLayouts: boolean): void {
	const choice = select(editor, 'data-template-select');
	if (!choice || !Object.keys(cards).length) return;
	const pictureFirst = editor.dataset.pictureFirst === 'true';
	const template = editor.dataset.sectionTemplate || 'content';
	const all = !pictureFirst && Boolean(editor.querySelector<HTMLInputElement>('[data-section-picker-card] [data-template-all]')?.checked);
	const fits = FITS[editor.dataset.sectionTemplate || 'content'] ?? FITS.content;
	const templates = Object.entries(cards).filter(([key, card]) => key !== CUSTOM && (pictureFirst ? Boolean(sectionDraws(template, 'slot_section', key)) : (all || (card.page_kinds ?? []).some((kind) => fits.includes(kind)))));
	const scenes = templates.filter(([, card]) => card.scene).map(([key, card]) => option(`slot:${key}`, card.label || key));
	const groups = [scenes.length ? `<optgroup label="Scenes">${scenes.join('')}</optgroup>` : ''];
	groups.push(...JOBS.map(([job, name]) => {
		const options = templates.filter(([, card]) => card.job === job && !card.scene).map(([key, card]) => option(`slot:${key}`, card.label || key));
		return options.length ? `<optgroup label="${name}">${options.join('')}</optgroup>` : '';
	}));
	if (pictureFirst) {
		groups.push(...Object.values(registryData(editor)).filter(entry => entry.type !== 'slot_section' && sectionDraws(template, entry.type, entry.defaultLayout)).map(entry => option(`type:${entry.type}`, entry.label)));
	}
	if (all) {
		const older = Object.values(registryData(editor))
			.filter((entry) => entry.type !== 'slot_section')
			.map((entry) => option(`type:${entry.type}`, entry.label));
		if (canEditLayouts) older.unshift(option(`slot:${CUSTOM}`, 'Custom layout (operators)'));
		if (older.length) groups.push(`<optgroup label="Older kinds of section">${older.join('')}</optgroup>`);
	}
	const previous = choice.value;
	choice.innerHTML = groups.join('');
	if (Array.from(choice.options).some((item) => item.value === previous)) choice.value = previous;
	updatePickerDetails(editor, cards);
}

/** The chosen template's looks and what it is for. */
export function updatePickerDetails(editor: HTMLElement, cards: Record<string, TemplateCard>): void {
	const value = select(editor, 'data-template-select')?.value ?? '';
	const card = value.startsWith('slot:') ? cards[value.slice(5)] : undefined;
	const looks = select(editor, 'data-look-select');
	if (looks) {
		looks.innerHTML = (card?.variants ?? []).map((variant) => option(variant.key, variant.label)).join('');
		looks.disabled = !card?.variants?.length;
	}
	refreshPictureLimit(editor);
	refreshHomeChoices(editor);
	const info = editor.querySelector<HTMLElement>('[data-section-picker-card] [data-template-info]');
	if (!info) return;
	if (card) {
		info.innerHTML = `<p>${escapeHtml(card.description || '')}</p>${card.use_when ? `<p class="text-[var(--site-color-text-muted)]">Use it for ${escapeHtml(card.use_when)}.</p>` : ''}`;
	} else {
		const entry = value.startsWith('type:') ? registryData(editor)[value.slice(5)] : undefined;
		info.innerHTML = entry ? `<p>${escapeHtml(entry.description)}</p>` : value === `slot:${CUSTOM}` ? '<p>A layout written by hand for this section.</p>' : '';
	}
}

/** What "Add section" adds: a template and its look, or an older kind of section. */
export function pickerChoice(editor: HTMLElement): PickerChoice | null {
	const value = select(editor, 'data-template-select')?.value ?? '';
	if (value.startsWith('slot:')) return { type: 'slot_section', layout: value.slice(5), variant: select(editor, 'data-look-select')?.value || undefined };
	if (value.startsWith('type:')) {
		const entry = registryData(editor)[value.slice(5)];
		return entry ? { type: entry.type, layout: entry.defaultLayout } : null;
	}
	return null;
}
