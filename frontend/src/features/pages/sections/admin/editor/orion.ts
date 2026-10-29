// Orion's section builder in the page editor, for operators: describe a
// section (with photos and words) to add a new one, or describe a change to
// a slot section. What comes back is put in the editor unsaved: saving the
// page keeps it, deleting the section or leaving the page discards it.
import { escapeHtml, imagePickerHtml } from './fields';

type SectionBuild = {
	status: 'built' | 'refused' | 'unavailable';
	section: Record<string, any> | null;
	description: string;
	notes: string;
	problems: string[];
	attempts: number;
	input_tokens: number;
	output_tokens: number;
	seconds: number;
};

const URL = '/api/orion/v1/section-builder/build';
const field = 'rounded border px-3 py-2';
const button = 'justify-self-start rounded-[var(--site-radius-button)] border border-[var(--site-color-border-soft)] px-3 py-2 text-sm';

async function requestBuild(body: Record<string, unknown>): Promise<SectionBuild> {
	const res = await fetch(URL, {
		method: 'POST',
		credentials: 'include',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify(body),
	});
	const payload = await res.json().catch(() => null);
	if (!res.ok) throw new Error(payload?.error?.message || `Request failed (${res.status})`);
	return payload.data as SectionBuild;
}

/** One photo row for the new-section form: the image picker and a remove button. */
export function orionPhotoHtml(): string {
	return `<div class="grid gap-2 rounded border border-[var(--admin-color-field-border)] p-3" data-orion-photo>${imagePickerHtml('', 'Site media')}<button type="button" class="justify-self-start rounded border px-2 py-1 text-xs" data-orion-action="remove-photo">Remove photo</button></div>`;
}

/** "Change with Orion" on a slot section's card. */
export function orionChangeHtml(): string {
	return `<details class="grid gap-2 rounded border border-dashed p-3" data-orion-change><summary class="cursor-pointer text-sm font-semibold">Change with Orion, operators only</summary><div class="mt-3 grid gap-3"><label class="grid gap-1 text-sm">What should change<textarea class="${field}" rows="3" maxlength="1000" data-orion-request placeholder="Larger photos, and the story on the left"></textarea></label><button type="button" class="${button}" data-orion-action="change">Change section</button><div class="text-sm" data-orion-status aria-live="polite"></div></div></details>`;
}

function setStatus(panel: Element, html: string): void {
	const status = panel.querySelector<HTMLElement>('[data-orion-status]');
	if (status) status.innerHTML = html;
}

function cost(build: SectionBuild): string {
	const calls = build.attempts === 1 ? '1 call' : `${build.attempts} calls`;
	return `${calls}, ${build.input_tokens + build.output_tokens} tokens, ${Math.round(build.seconds)} seconds`;
}

function report(build: SectionBuild, done: string): string {
	if (build.status === 'built') {
		const notes = build.notes ? `<p class="text-[var(--site-color-text-muted)]">Orion's note: ${escapeHtml(build.notes)}</p>` : '';
		return `<p><strong>${escapeHtml(done)}</strong> ${escapeHtml(build.description)}</p>${notes}<p class="text-xs text-[var(--site-color-text-muted)]">${escapeHtml(cost(build))}. Save the page to keep it.</p>`;
	}
	const why = build.problems.map((problem) => `<li>${escapeHtml(problem)}</li>`).join('');
	const what = build.status === 'refused' ? 'Orion’s section did not pass the checks, so nothing was added.' : 'Orion could not be reached, so nothing was added.';
	return `<p><strong>${what}</strong></p><ul class="list-disc pl-5 text-[var(--site-color-text-muted)]">${why}</ul><p class="text-xs text-[var(--site-color-text-muted)]">${escapeHtml(cost(build))}.</p>`;
}

// onBuilt may rebuild the panel (a changed card is drawn again); it returns the one to report in.
async function run(panel: HTMLElement, trigger: HTMLButtonElement, body: Record<string, unknown>, done: string, onBuilt: (section: Record<string, any>) => HTMLElement | void): Promise<void> {
	trigger.disabled = true;
	setStatus(panel, '<p class="text-[var(--site-color-text-muted)]">Orion is designing the section. This takes about 15 seconds…</p>');
	try {
		const build = await requestBuild(body);
		const shown = build.status === 'built' && build.section ? onBuilt(build.section) || panel : panel;
		setStatus(shown, report(build, done));
	} catch (error) {
		setStatus(panel, `<p><strong>Nothing was added.</strong> ${escapeHtml(error instanceof Error ? error.message : String(error))}</p>`);
	} finally {
		trigger.disabled = false;
	}
}

export type OrionHandlers = {
	/** Adds a new section to the page and selects it. */
	add: (section: Record<string, any>) => void;
	/** The current content of a slot section card (source, css, values). */
	read: (card: Element) => Record<string, unknown>;
	/** Puts new content into a slot section card, keeping its id. */
	replace: (card: HTMLElement, content: Record<string, any>) => void;
};

/** Handles a click on an Orion button; returns true when it was one. */
export function handleOrionClick(target: HTMLElement, editor: HTMLElement, handlers: OrionHandlers): boolean {
	const trigger = target.closest<HTMLButtonElement>('[data-orion-action]');
	if (!trigger) return false;
	const action = trigger.dataset.orionAction;
	if (action === 'add-photo') {
		const photos = editor.querySelector<HTMLElement>('[data-orion-photos]');
		photos?.insertAdjacentHTML('beforeend', orionPhotoHtml());
		(window as any).initImagePathPickers?.(photos);
		return true;
	}
	if (action === 'remove-photo') {
		trigger.closest('[data-orion-photo]')?.remove();
		return true;
	}
	const panel = trigger.closest<HTMLElement>(action === 'change' ? '[data-orion-change]' : '[data-orion-builder]');
	if (!panel) return true;
	const request = panel.querySelector<HTMLTextAreaElement>('[data-orion-request]')?.value.trim() ?? '';
	if (request.length < 3) {
		setStatus(panel, '<p>Describe the section first.</p>');
		return true;
	}
	if (action === 'build') {
		const copy = panel.querySelector<HTMLTextAreaElement>('[data-orion-copy]')?.value.trim() ?? '';
		const paths = Array.from(panel.querySelectorAll<HTMLInputElement>('[data-orion-photo] [data-image-path-input]'))
			.map((input) => input.value.trim())
			.filter(Boolean);
		void run(panel, trigger, { request, copy_text: copy, image_paths: paths }, 'Added below:', handlers.add);
	}
	if (action === 'change') {
		const card = trigger.closest<HTMLElement>('[data-section-editor-card]');
		if (!card) return true;
		const current = handlers.read(card);
		void run(panel, trigger, { request, current }, 'Changed:', (section) => {
			handlers.replace(card, section.content);
			const fresh = card.querySelector<HTMLDetailsElement>('[data-orion-change]');
			if (fresh) fresh.open = true;
			return fresh ?? undefined;
		});
	}
	return true;
}
