// "Ask Orion" in the page editor: a request in plain words about this page,
// in a floating panel. The page's sections come back changed, put in the
// editor unsaved, with an Undo until the next request. A question, a "done on
// another screen" or a "needs a new design" answer changes nothing; the last
// offers to have the section builder design it. Help's "Open … with Ask Orion"
// arrives as ?ask=… on the address, or as an event when already on the page.
import { escapeHtml } from './fields';

type PageAnswer = {
	status: 'change' | 'question' | 'design' | 'elsewhere' | 'refused' | 'unavailable';
	sections: Array<Record<string, unknown>> | null;
	summary: string;
	question: string;
	changes: string[];
	problems: string[];
	link: string | null;
	link_label: string | null;
	attempts: number;
	input_tokens: number;
	output_tokens: number;
	seconds: number;
};

type SectionBuild = {
	status: 'built' | 'refused' | 'unavailable';
	section: Record<string, unknown> | null;
	description: string;
	problems: string[];
};

export type AskHandlers = {
	/** The page's sections as the editor has them now. */
	read: () => Array<Record<string, unknown>>;
	/** Replaces every section in the editor. */
	replaceAll: (sections: Array<Record<string, unknown>>) => void;
	/** Adds one new section at the end and opens it. */
	add: (section: Record<string, any>) => void;
};

const ASK_URL = '/api/orion/v1/ask/page';
const BUILD_URL = '/api/orion/v1/section-builder/build';
const muted = 'color: #555';
const small = 'padding: 0.25rem 0.75rem; min-height: 36px; border: 1px solid #ccc; border-radius: 0.375rem; background: #fff; cursor: pointer; justify-self: start';
// The sections before Orion's last change, for Undo.
const before = new WeakMap<HTMLElement, Array<Record<string, unknown>>>();

async function post<T>(url: string, body: Record<string, unknown>): Promise<T> {
	const res = await fetch(url, {
		method: 'POST',
		credentials: 'include',
		headers: { 'Content-Type': 'application/json' },
		body: JSON.stringify(body),
	});
	const payload = await res.json().catch(() => null);
	if (!res.ok) throw new Error(payload?.error?.message || `Request failed (${res.status})`);
	return payload.data as T;
}

function cost(answer: PageAnswer): string {
	const calls = answer.attempts === 1 ? '1 call' : `${answer.attempts} calls`;
	return `<p style="${muted}; font-size: 0.75rem">${calls}, ${answer.input_tokens + answer.output_tokens} tokens, ${Math.round(answer.seconds)} seconds.</p>`;
}

function list(items: string[]): string {
	return items.length ? `<ul style="margin: 0; padding-left: 1.25rem; list-style: disc">${items.map((item) => `<li>${escapeHtml(item)}</li>`).join('')}</ul>` : '';
}

function report(answer: PageAnswer): string {
	if (answer.status === 'change') {
		return `<p><strong>Done, not saved yet.</strong> ${escapeHtml(answer.summary)}</p>${list(answer.changes)}<p>Preview it, then Save page to keep it, or undo.</p><button type="button" style="${small}" data-ask-action="undo">Undo Orion’s change</button>${cost(answer)}`;
	}
	if (answer.status === 'question') {
		return `<p><strong>Orion asks:</strong> ${escapeHtml(answer.question || answer.summary)}</p><p style="${muted}">Add your answer to the request and ask again. Nothing was changed.</p>${cost(answer)}`;
	}
	if (answer.status === 'elsewhere') {
		const link = answer.link ? `<a style="${small}; display: inline-flex; align-items: center; color: inherit; text-decoration: none" href="${escapeHtml(answer.link)}">${escapeHtml(answer.link_label || 'Open')}</a>` : '';
		return `<p><strong>That is done on another screen.</strong> ${escapeHtml(answer.summary)}</p>${link}<p style="${muted}">Nothing was changed. Save this page first if you changed it.</p>${cost(answer)}`;
	}
	if (answer.status === 'design') {
		return `<p><strong>No template does this yet.</strong> ${escapeHtml(answer.summary)}</p><button type="button" style="${small}" data-ask-action="design">Design it with Orion</button><p style="${muted}">Orion designs a new section and adds it at the end, unsaved. It takes about 15 seconds.</p>${cost(answer)}`;
	}
	const what = answer.status === 'refused' ? 'Orion’s change did not pass the checks, so nothing was changed.' : 'Orion could not be reached, so nothing was changed.';
	return `<p><strong>${what}</strong></p><div style="${muted}">${list(answer.problems)}</div>${cost(answer)}`;
}

function setStatus(panel: Element, html: string): void {
	const status = panel.querySelector<HTMLElement>('[data-ask-status]');
	if (status) status.innerHTML = html;
}

function setOpen(root: HTMLElement, open: boolean): void {
	const panel = root.querySelector<HTMLElement>('[data-ask-panel]');
	if (!panel) return;
	panel.hidden = !open;
	root.querySelectorAll('[data-ask-toggle]').forEach((button) => button.setAttribute('aria-expanded', String(open)));
	if (open) root.querySelector<HTMLTextAreaElement>('[data-ask-request]')?.focus();
}

/** Opens the panel with a request ready, from Help's button or ?ask= on the address. */
export function initAskOrion(editor: HTMLElement): void {
	const root = editor.querySelector<HTMLElement>('[data-ask-orion]');
	if (!root) return;
	const fill = (request: string) => {
		const box = root.querySelector<HTMLTextAreaElement>('[data-ask-request]');
		if (box && request) box.value = request;
		setOpen(root, true);
	};
	const params = new URLSearchParams(window.location.search);
	const asked = params.get('ask');
	if (asked) {
		fill(asked);
		// Taken: a reload should not fill it again.
		params.delete('ask');
		const rest = params.toString();
		history.replaceState(null, '', `${window.location.pathname}${rest ? `?${rest}` : ''}${window.location.hash}`);
	}
	window.addEventListener('fabermax:ask-orion', (event) => fill(String((event as CustomEvent).detail?.request || '')));
	const view = root.querySelector<HTMLAnchorElement>('[data-ask-view]');
	if (view) view.href = editor.dataset.pagePath || '/';
}

/** Opens the page with the editor's unsaved sections in a new tab; nothing is saved. */
function preview(editor: HTMLElement, sections: Array<Record<string, unknown>>): void {
	const page = editor.closest('form')?.querySelector<HTMLInputElement>('input[name="id"]')?.value;
	if (!page) return;
	const form = document.createElement('form');
	form.method = 'POST';
	form.action = '/admin/preview';
	form.target = '_blank';
	form.hidden = true;
	for (const [name, value] of [['id', page], ['content_json', JSON.stringify({ schema: 'page.sections.v1', sections })]]) {
		const input = document.createElement('input');
		input.type = 'hidden';
		input.name = name;
		input.value = value;
		form.appendChild(input);
	}
	document.body.appendChild(form);
	form.submit();
	form.remove();
}

/** Handles a click in the Ask Orion panel; returns true when it was one. */
export function handleAskClick(target: HTMLElement, editor: HTMLElement, handlers: AskHandlers): boolean {
	const root = target.closest<HTMLElement>('[data-ask-orion]');
	if (!root) return false;
	if (target.closest('[data-ask-toggle]')) {
		setOpen(root, root.querySelector<HTMLElement>('[data-ask-panel]')?.hidden ?? true);
		return true;
	}
	const trigger = target.closest<HTMLButtonElement>('[data-ask-action]');
	if (!trigger) return true;
	const action = trigger.dataset.askAction;
	if (action === 'preview') {
		preview(editor, handlers.read());
		return true;
	}
	if (action === 'save') {
		// The page's own Save: the same form, so it is saved exactly as from the bottom of the page.
		editor.closest('form')?.requestSubmit();
		return true;
	}
	const request = root.querySelector<HTMLTextAreaElement>('[data-ask-request]')?.value.trim() ?? '';
	if (action === 'undo') {
		const sections = before.get(root);
		if (sections) handlers.replaceAll(sections);
		before.delete(root);
		setStatus(root, '<p>Undone: the sections are as they were before Orion’s change.</p>');
		return true;
	}
	if (request.length < 3) {
		setStatus(root, '<p>Say what should change first.</p>');
		return true;
	}
	trigger.disabled = true;
	if (action === 'design') {
		setStatus(root, `<p style="${muted}">Orion is designing the section. This takes about 15 seconds…</p>`);
		void post<SectionBuild>(BUILD_URL, { request, copy_text: '', image_paths: [] })
			.then((build) => {
				if (build.status === 'built' && build.section) {
					handlers.add(build.section);
					setStatus(root, `<p><strong>Added at the end, not saved yet.</strong> ${escapeHtml(build.description)}</p><p>Move it where it belongs, then save the page; or delete it.</p>`);
				} else {
					setStatus(root, `<p><strong>Orion’s design did not pass the checks, so nothing was added.</strong></p><div style="${muted}">${list(build.problems)}</div>`);
				}
			})
			.catch((error) => setStatus(root, `<p><strong>Nothing was added.</strong> ${escapeHtml(error instanceof Error ? error.message : String(error))}</p>`))
			.finally(() => {
				trigger.disabled = false;
			});
		return true;
	}
	const sections = handlers.read();
	setStatus(root, `<p style="${muted}">Orion is working on the page. This takes a few seconds…</p>`);
	void post<PageAnswer>(ASK_URL, { request, title: editor.dataset.pageTitle || '', path: editor.dataset.pagePath || '', sections })
		.then((answer) => {
			if (answer.status === 'change' && answer.sections) {
				before.set(root, sections);
				handlers.replaceAll(answer.sections);
			}
			setStatus(root, report(answer));
		})
		.catch((error) => setStatus(root, `<p><strong>Nothing was changed.</strong> ${escapeHtml(error instanceof Error ? error.message : String(error))}</p>`))
		.finally(() => {
			trigger.disabled = false;
		});
	return true;
}
