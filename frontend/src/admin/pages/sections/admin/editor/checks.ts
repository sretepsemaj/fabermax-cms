// Checks on a slot section's form as it is filled in, with the server's own rules
// (app/cms/slot_layouts/values.py): a problem shows under its field in plain words
// as soon as it is made, and saving stops at the first one, with a list of what
// is left to fix. The server still checks everything when the page is saved.
import { escapeHtml } from './fields';
import { linkProblem } from './slotLink';

const PROBLEM = 'text-xs font-medium text-red-700';

function photoProblem(wrapper: Element): string {
	const path = wrapper.querySelector<HTMLInputElement>('[data-section-image-field="path"]')?.value.trim() ?? '';
	const alt = wrapper.querySelector<HTMLInputElement>('[data-section-image-field="alt"]')?.value.trim() ?? '';
	return path && !alt ? 'Add a description of the photo: what it shows, for people who cannot see it.' : '';
}

function problemOf(wrapper: HTMLElement): string {
	if (wrapper.dataset.slotKind === 'link') return linkProblem(wrapper);
	if (wrapper.dataset.slotKind === 'image') return photoProblem(wrapper);
	return '';
}

function show(wrapper: HTMLElement, problem: string): void {
	let line = wrapper.querySelector<HTMLElement>(':scope > [data-slot-problem]');
	if (!problem) {
		line?.remove();
		return;
	}
	if (!line) {
		line = document.createElement('p');
		line.className = PROBLEM;
		line.dataset.slotProblem = '';
		line.setAttribute('role', 'alert');
		wrapper.appendChild(line);
	}
	line.textContent = problem;
}

/** Re-checks the field that was just changed. */
export function checkChangedField(target: EventTarget | null): void {
	const wrapper = (target as HTMLElement | null)?.closest?.<HTMLElement>('[data-slot-kind="link"], [data-slot-kind="image"]');
	if (wrapper) show(wrapper, problemOf(wrapper));
}

export type Problem = { field: HTMLElement; sectionId: string; text: string };

/** Every problem in the editor's slot sections, shown under its field, in page order. */
export function checkAll(editor: HTMLElement): Problem[] {
	const problems: Problem[] = [];
	const sections = Array.from(editor.querySelectorAll<HTMLElement>('[data-section-editor-card]'));
	sections.forEach((card, index) => {
		const name = card.closest('[data-page-section]')?.querySelector('[data-section-label]')?.textContent?.trim() || 'Section';
		card.querySelectorAll<HTMLElement>('[data-slot-kind="link"], [data-slot-kind="image"]').forEach((field) => {
			const text = problemOf(field);
			show(field, text);
			if (!text) return;
			const heading = field.closest('[data-story-part]')?.querySelector(':scope > h3') ?? field.querySelector('.text-sm.font-semibold');
			const own = heading?.textContent?.trim() || 'A field';
			const item = field.closest('[data-slot-item]')?.querySelector('[data-slot-item-heading]')?.textContent?.trim();
			const label = item ? `${item}, ${own}` : own;
			problems.push({ field, sectionId: card.dataset.sectionId || '', text: `Section ${index + 1} (${name}), ${label}: ${text}` });
		});
	});
	return problems;
}

/** The list above the sections of what is left to fix, each a button to its field; empty hides it. */
export function showProblemList(editor: HTMLElement, problems: Problem[]): void {
	let box = editor.querySelector<HTMLElement>('[data-slot-problem-list]');
	if (!problems.length) {
		box?.remove();
		return;
	}
	if (!box) {
		box = document.createElement('div');
		box.dataset.slotProblemList = '';
		box.setAttribute('role', 'alert');
		box.className = 'grid gap-2 rounded border border-red-300 bg-red-50 p-4 text-sm text-red-900';
		editor.prepend(box);
	}
	const count = problems.length === 1 ? '1 thing to fix' : `${problems.length} things to fix`;
	box.innerHTML = `<strong>The page was not saved yet: ${count}.</strong><ul class="grid gap-1">${problems
		.map((problem, index) => `<li><button type="button" class="text-left underline" data-slot-problem-go="${index}">${escapeHtml(problem.text)}</button></li>`)
		.join('')}</ul>`;
}

/** Saving stops at the first problem, opens its section and goes to its field; the list links to each. */
export function bindSaveChecks(editor: HTMLElement, form: HTMLFormElement | null, openSection: (id: string) => void): void {
	let problems: Problem[] = [];
	const goTo = (problem: Problem | undefined) => {
		if (!problem) return;
		// The field may sit in a closed card: open every card around it first.
		for (let fold = problem.field.closest('details'); fold; fold = fold.parentElement?.closest('details') ?? null) fold.open = true;
		openSection(problem.sectionId);
		problem.field.scrollIntoView({ block: 'center' });
		problem.field.querySelector<HTMLElement>('input, select, textarea')?.focus({ preventScroll: true });
	};
	form?.addEventListener('submit', (event) => {
		// Only a save is checked: Delete submits the same form to another address.
		if ((event as SubmitEvent).submitter?.hasAttribute('formaction')) return;
		problems = checkAll(editor);
		showProblemList(editor, problems);
		if (!problems.length) return;
		event.preventDefault();
		goTo(problems[0]);
	});
	editor.addEventListener('click', (event) => {
		const go = (event.target as HTMLElement | null)?.closest<HTMLElement>('[data-slot-problem-go]');
		if (go) goTo(problems[Number(go.dataset.slotProblemGo)]);
	});
}
