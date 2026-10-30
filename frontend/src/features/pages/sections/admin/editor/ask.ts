// "Ask Orion" in the page editor: a request in plain words about this page.
// The page's sections come back changed, put in the editor unsaved, with an
// Undo until the next request; a question or a "needs a new design" answer
// changes nothing.
import { escapeHtml } from './fields';

type PageAnswer = {
	status: 'change' | 'question' | 'design' | 'refused' | 'unavailable';
	sections: Array<Record<string, unknown>> | null;
	summary: string;
	question: string;
	changes: string[];
	problems: string[];
	attempts: number;
	input_tokens: number;
	output_tokens: number;
	seconds: number;
};

export type AskHandlers = {
	/** The page's sections as the editor has them now. */
	read: () => Array<Record<string, unknown>>;
	/** Replaces every section in the editor. */
	replaceAll: (sections: Array<Record<string, unknown>>) => void;
};

const URL = '/api/orion/v1/ask/page';
const muted = 'text-[var(--site-color-text-muted)]';
const button = 'justify-self-start rounded border px-3 py-1 text-sm';
// The sections before Orion's last change, for Undo.
const before = new WeakMap<HTMLElement, Array<Record<string, unknown>>>();

async function ask(body: Record<string, unknown>): Promise<PageAnswer> {
	const res = await fetch(URL, {
		method: 'POST',
		credentials: 'include',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify(body),
	});
	const payload = await res.json().catch(() => null);
	if (!res.ok) throw new Error(payload?.error?.message || `Request failed (${res.status})`);
	return payload.data as PageAnswer;
}

function cost(answer: PageAnswer): string {
	const calls = answer.attempts === 1 ? '1 call' : `${answer.attempts} calls`;
	return `<p class="text-xs ${muted}">${calls}, ${answer.input_tokens + answer.output_tokens} tokens, ${Math.round(answer.seconds)} seconds.</p>`;
}

function list(items: string[]): string {
	return items.length ? `<ul class="list-disc pl-5">${items.map((item) => `<li>${escapeHtml(item)}</li>`).join('')}</ul>` : '';
}

function report(answer: PageAnswer): string {
	if (answer.status === 'change') {
		return `<p><strong>Done, not saved yet.</strong> ${escapeHtml(answer.summary)}</p>${list(answer.changes)}<p>Look over the sections below, then save the page to keep it.</p><button type="button" class="${button}" data-ask-action="undo">Undo Orion’s change</button>${cost(answer)}`;
	}
	if (answer.status === 'question') {
		return `<p><strong>Orion asks:</strong> ${escapeHtml(answer.question || answer.summary)}</p><p class="${muted}">Add your answer to the request above and ask again. Nothing was changed.</p>${cost(answer)}`;
	}
	if (answer.status === 'design') {
		return `<p><strong>No template does this yet.</strong> ${escapeHtml(answer.summary)}</p><p class="${muted}">“Build a section with Orion” below can design a new one. Nothing was changed.</p>${cost(answer)}`;
	}
	const what = answer.status === 'refused' ? 'Orion’s change did not pass the checks, so nothing was changed.' : 'Orion could not be reached, so nothing was changed.';
	return `<p><strong>${what}</strong></p><div class="${muted}">${list(answer.problems)}</div>${cost(answer)}`;
}

function setStatus(panel: Element, html: string): void {
	const status = panel.querySelector<HTMLElement>('[data-ask-status]');
	if (status) status.innerHTML = html;
}

/** Handles a click on an Ask Orion button; returns true when it was one. */
export function handleAskClick(target: HTMLElement, editor: HTMLElement, handlers: AskHandlers): boolean {
	const trigger = target.closest<HTMLButtonElement>('[data-ask-action]');
	const panel = trigger?.closest<HTMLElement>('[data-ask-orion]');
	if (!trigger || !panel) return false;
	if (trigger.dataset.askAction === 'undo') {
		const sections = before.get(panel);
		if (sections) handlers.replaceAll(sections);
		before.delete(panel);
		setStatus(panel, `<p>Undone: the sections are as they were before Orion’s change.</p>`);
		return true;
	}
	const request = panel.querySelector<HTMLTextAreaElement>('[data-ask-request]')?.value.trim() ?? '';
	if (request.length < 3) {
		setStatus(panel, '<p>Say what should change first.</p>');
		return true;
	}
	const sections = handlers.read();
	trigger.disabled = true;
	setStatus(panel, `<p class="${muted}">Orion is working on the page. This takes about 20 seconds…</p>`);
	void ask({ request, title: editor.dataset.pageTitle || '', path: editor.dataset.pagePath || '', sections })
		.then((answer) => {
			if (answer.status === 'change' && answer.sections) {
				before.set(panel, sections);
				handlers.replaceAll(answer.sections);
			}
			setStatus(panel, report(answer));
		})
		.catch((error) => setStatus(panel, `<p><strong>Nothing was changed.</strong> ${escapeHtml(error instanceof Error ? error.message : String(error))}</p>`))
		.finally(() => {
			trigger.disabled = false;
		});
	return true;
}
