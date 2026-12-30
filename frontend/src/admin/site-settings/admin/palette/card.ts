// The palette card in Site settings: seven circles, a live preview, readability warnings,
// "Start from one color" and ready palettes. Every change only fills the form; Save stores it.
import { normalizeHexColor } from '../../../../lib/cssColor';
import {
	PALETTE_KEYS,
	paletteFromOneColor,
	paletteProblems,
	wordsOn,
	type PaletteColors,
	type PaletteKey,
} from '../../core/palette';

function inputs(root: HTMLElement): Map<PaletteKey, HTMLInputElement> {
	const found = new Map<PaletteKey, HTMLInputElement>();
	root.querySelectorAll<HTMLInputElement>('[data-palette-color]').forEach((input) => {
		found.set(input.dataset.paletteColor as PaletteKey, input);
	});
	return found;
}

function readPalette(root: HTMLElement): PaletteColors {
	const fields = inputs(root);
	return Object.fromEntries(PALETTE_KEYS.map((key) => [key, fields.get(key)?.value ?? '#000000'])) as PaletteColors;
}

function setSource(root: HTMLElement, source: string, readyKey = ''): void {
	const sourceInput = root.querySelector<HTMLInputElement>('[name="palette_source"]');
	const readyInput = root.querySelector<HTMLInputElement>('[name="palette_ready_key"]');
	if (sourceInput) sourceInput.value = source;
	if (readyInput) readyInput.value = readyKey;
	root.querySelectorAll<HTMLElement>('[data-palette-ready]').forEach((button) => {
		button.setAttribute('aria-pressed', String(Boolean(readyKey) && button.dataset.paletteReady === readyKey));
	});
}

// Redraws the hex codes, the preview and the warnings from the seven inputs.
function update(root: HTMLElement): void {
	const palette = readPalette(root);
	PALETTE_KEYS.forEach((key) => {
		const hex = root.querySelector<HTMLElement>(`[data-palette-hex="${key}"]`);
		if (hex) hex.textContent = palette[key];
	});

	const preview = root.querySelector<HTMLElement>('[data-palette-preview]');
	if (preview) {
		PALETTE_KEYS.forEach((key) => preview.style.setProperty(`--palette-${key}`, palette[key]));
		preview.style.setProperty('--palette-on-brand', wordsOn(palette.brand, palette));
		preview.style.setProperty('--palette-on-accent', wordsOn(palette.accent, palette));
		preview.style.setProperty('--palette-on-dark', wordsOn(palette.dark, palette));
	}

	const list = root.querySelector<HTMLElement>('[data-palette-problems]');
	if (list) {
		const template = list.dataset.template ?? '{words} is hard to read on {ground}.';
		const name = (key: PaletteKey) => root.querySelector<HTMLElement>(`[data-palette-name="${key}"]`)?.textContent?.trim() ?? key;
		const problems = paletteProblems(palette);
		list.replaceChildren(...problems.map((problem) => {
			const item = document.createElement('li');
			item.textContent = template.replace('{words}', name(problem.words)).replace('{ground}', name(problem.ground));
			return item;
		}));
		list.hidden = problems.length === 0;
	}
}

// Fills the seven circles, for example from a ready palette or Orion's draft.
export function setPaletteColors(root: HTMLElement, colors: Partial<PaletteColors>): void {
	const card = root.matches('[data-palette-card]') ? root : root.querySelector<HTMLElement>('[data-palette-card]');
	if (!card) return;
	const fields = inputs(card);
	PALETTE_KEYS.forEach((key) => {
		const value = normalizeHexColor(colors[key]);
		const input = fields.get(key);
		if (value && input) input.value = value;
	});
	update(card);
}

export function initPaletteCard(card: HTMLElement): void {
	card.querySelectorAll<HTMLInputElement>('[data-palette-color]').forEach((input) => {
		input.addEventListener('input', () => {
			setSource(card, 'human');
			update(card);
		});
	});

	card.querySelector('[data-palette-make]')?.addEventListener('click', () => {
		const seed = card.querySelector<HTMLInputElement>('[data-palette-seed]')?.value ?? '';
		const mode = card.querySelector<HTMLInputElement>('[name="palette_seed_mode"]:checked')?.value === 'dark' ? 'dark' : 'light';
		const brand = normalizeHexColor(seed);
		if (!brand) return;
		setPaletteColors(card, paletteFromOneColor(brand, mode));
		setSource(card, 'human');
	});

	card.querySelectorAll<HTMLElement>('[data-palette-ready]').forEach((button) => {
		button.addEventListener('click', () => {
			try {
				setPaletteColors(card, JSON.parse(button.dataset.colors ?? '{}') as Partial<PaletteColors>);
				setSource(card, 'ready', button.dataset.paletteReady ?? '');
			} catch {
				// A broken ready palette leaves the circles as they are.
			}
		});
	});

	update(card);
}
