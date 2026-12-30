import { patchAdminSiteConfig } from '../../../../site-settings/admin/api';
import { PALETTE_KEYS, PALETTE_NAMES, READABLE } from '../../../../site-settings/core/palette';
import { contrast } from '../../../../site-settings/core/palette/colors';
import { storyPalette } from '../../../../site-settings/core/storyPalette';
import { escapeHtml } from './fields';

type Palette = ReturnType<typeof storyPalette>;
const states = new WeakMap<HTMLElement, { palette: Palette; saving: Promise<void> }>();
const pressed = 'aria-pressed:outline aria-pressed:outline-2 aria-pressed:outline-offset-2';
const hex = (value: unknown): value is string => typeof value === 'string' && /^#[a-f\d]{6}$/i.test(value);

function dot(name: string, color: string) {
	if (!hex(color)) return '';
	return `<button type="button" class="h-7 w-7 rounded-full border ${pressed}" aria-label="${escapeHtml(name)}" title="${escapeHtml(name)}" data-dot="${color}" style="background-color:${color}"></button>`;
}

export function storyColorField(value: unknown) {
	return `<fieldset class="grid gap-2" data-story-colors><legend class="text-sm font-semibold">Words colour</legend>
		<input type="hidden" data-story-choice="words_color" value="${hex(value) ? value.toLowerCase() : ''}">
		<div class="flex flex-wrap items-center gap-2">
		<button type="button" class="rounded border px-2 ${pressed}" data-dot="">Same as site</button>
		<span class="contents" data-site-dots></span><span class="contents" data-custom-dots></span>
		<button type="button" class="rounded border px-2 ${pressed}" data-other>Other colour…</button>
		<input type="color" hidden aria-label="Choose another colour"></div>
		<span role="status" hidden>Low contrast: these words may be hard to read.</span>
		<span data-save-error hidden>Could not save this dot for other cards. Try picking it again.</span></fieldset>`;
}

function selection(group: HTMLElement, palette: Palette) {
	const value = group.querySelector<HTMLInputElement>('[data-story-choice]')!.value;
	let matched = false;
	for (const dot of group.querySelectorAll<HTMLButtonElement>('[data-dot]')) {
		const selected = dot.dataset.dot === value;
		dot.setAttribute('aria-pressed', String(selected));
		matched ||= selected;
	}
	group.querySelector('[data-other]')!.setAttribute('aria-pressed', String(!matched));
	group.querySelector<HTMLInputElement>('[type=color]')!.value = value || palette.dots.text;
	group.querySelector<HTMLElement>('[role=status]')!.hidden = !value || contrast(value, palette.background) >= READABLE;
}

/** Also refresh a card restored by Undo. */
export function refreshStoryDots(root: ParentNode, editor: HTMLElement) {
	const palette = states.get(editor)?.palette;
	if (!palette) return;
	for (const group of root.querySelectorAll<HTMLElement>('[data-story-colors]')) {
		group.querySelector('[data-custom-dots]')!.innerHTML = palette.custom.map(color => dot(color, color)).join('');
		selection(group, palette);
	}
}

/** Share dot changes only within this site's editor; serialize writes in picker order. */
export function bindStoryColors(mount: HTMLElement) {
	const group = mount.querySelector<HTMLElement>('[data-story-colors]');
	const editor = mount.closest<HTMLElement>('[data-page-sections-editor]');
	if (!editor || !group) return;
	if (!states.has(editor)) {
		const data = editor.closest('form')?.dataset.storyPalette;
		states.set(editor, { palette: data ? JSON.parse(data) : storyPalette(), saving: Promise.resolve() });
	}
	const state = states.get(editor)!;
	const { palette } = state;
	const dots = PALETTE_KEYS.map(key => dot(PALETTE_NAMES[key], palette.dots[key]));
	const siteColors = Object.values(palette.dots);
	if (!siteColors.includes('#000000')) dots.push(dot('Black', '#000000'));
	if (!siteColors.includes('#ffffff')) dots.push(dot('White', '#ffffff'));
	group.querySelector('[data-site-dots]')!.innerHTML = dots.join('');
	refreshStoryDots(mount, editor);
	const input = group.querySelector<HTMLInputElement>('[type=color]')!;
	const choice = group.querySelector<HTMLInputElement>('[data-story-choice]')!;
	const choose = (value: string) => {
		choice.value = value;
		selection(group, palette);
		choice.dispatchEvent(new Event('input', { bubbles: true }));
	};
	group.addEventListener('click', event => {
		const button = (event.target as Element).closest('button');
		if (button?.hasAttribute('data-other')) input.click();
		else if (button?.dataset.dot !== undefined) choose(button.dataset.dot);
	});
	input.addEventListener('change', () => {
		const color = input.value.toLowerCase();
		choose(color);
		const error = group.querySelector<HTMLElement>('[data-save-error]')!;
		state.saving = state.saving.then(async () => {
			const custom = [color, ...palette.custom.filter(other => other !== color)].slice(0, 12);
			// Saving the page may navigate away while this small PATCH is in flight.
			await patchAdminSiteConfig({ theme: { story_words_colors: custom } }, { keepalive: true });
			palette.custom = custom;
			error.hidden = true;
			refreshStoryDots(editor, editor);
		}).catch(() => { error.hidden = false; });
	});
}
