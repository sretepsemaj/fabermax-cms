import {
	createConfirmedMessage,
	createEditMessage,
	createSeedMessage,
	createSummaryMessage,
} from '../../core/messages';
import { loadOrionState, saveOrionState } from '../../core/storage';
import type { OrionLabels, OrionMessage, OrionMessageAction, OrionPageContext } from '../../core/types';
import { buildLocalSummary, defaultWorkflowState } from '../../core/workflow';

type AssistantElements = {
	root: HTMLElement;
	launcher: HTMLButtonElement | null;
	panel: HTMLElement | null;
	header: HTMLElement | null;
	form: HTMLFormElement | null;
	input: HTMLTextAreaElement | null;
	messagesEl: HTMLElement | null;
	collapseButton: HTMLElement | null;
	expandButton: HTMLElement | null;
	closeButton: HTMLElement | null;
	clearButton: HTMLElement | null;
};

function readJson<T>(value: string | undefined, fallback: T): T {
	if (!value) return fallback;
	try {
		return JSON.parse(value) as T;
	} catch {
		return fallback;
	}
}

function getElements(root: HTMLElement): AssistantElements {
	return {
		root,
		launcher: document.getElementById('orion-launcher') as HTMLButtonElement | null,
		panel: document.getElementById('orion-panel') as HTMLElement | null,
		header: document.getElementById('orion-panel-header') as HTMLElement | null,
		form: document.getElementById('orion-form') as HTMLFormElement | null,
		input: document.getElementById('orion-input') as HTMLTextAreaElement | null,
		messagesEl: document.getElementById('orion-messages'),
		collapseButton: document.getElementById('orion-collapse'),
		expandButton: document.getElementById('orion-expand'),
		closeButton: document.getElementById('orion-close'),
		clearButton: document.getElementById('orion-clear'),
	};
}

export function initOrionAssistant(root: HTMLElement): void {
	const fallbackContext: OrionPageContext = {
		key: 'site_profile',
		step: 'Step 01',
		title: 'Site Profile',
		goal: 'Understand what kind of site we are building.',
		prompt: 'Tell me what kind of site we are building.',
		allowedActions: [],
	};
	const fallbackLabels: OrionLabels = {
		shortReply: 'I have this note. For the next step, add a little more context: the site name, what kind of work this is, who it is for, and the feeling you want.',
		heldReply: 'Got it. I am holding that as context for {title}.\n\nNext Orion step: turn this message into structured fields, show you a plain-language summary, and ask before anything is saved.',
		summaryIntro: 'Here is what I understood:',
		summarySiteType: 'Site type',
		summaryWork: 'Work',
		summaryAudience: 'Audience',
		summaryTone: 'Tone',
		summaryMissing: 'Still missing',
		summaryEmpty: 'Not sure yet',
		confirmSummary: 'Looks right',
		editSummary: 'Edit',
		confirmedReply: 'Great. I will treat this as confirmed context. The next step will be preparing a site profile proposal, and I will ask before saving anything.',
		editReply: 'No problem. Tell me what to change or add.',
	};

	const context = readJson(root.dataset.pageContext, fallbackContext);
	const labels = readJson(root.dataset.labels, fallbackLabels);
	const pathname = root.dataset.pathname || window.location.pathname;
	const elements = getElements(root);
	let state = loadOrionState();

	function workflow() {
		const existing = state.workflowsByPath[pathname];
		if (existing) return existing;
		const next = defaultWorkflowState();
		state.workflowsByPath[pathname] = next;
		return next;
	}

	function messages(): OrionMessage[] {
		const existing = state.messagesByPath[pathname];
		if (existing?.length) {
			if (existing.length === 1 && existing[0]?.role === 'assistant' && !existing[0]?.actions?.length) {
				const seeded = [createSeedMessage(context)];
				state.messagesByPath[pathname] = seeded;
				return seeded;
			}
			return existing;
		}
		const seeded = [createSeedMessage(context)];
		state.messagesByPath[pathname] = seeded;
		return seeded;
	}

	function renderMessages(): void {
		if (!elements.messagesEl) return;
		elements.messagesEl.innerHTML = '';
		for (const message of messages()) {
			const item = document.createElement('div');
			item.className = `orion-message orion-message--${message.role}`;
			item.textContent = message.text;
			elements.messagesEl.appendChild(item);

			if (message.actions?.length) {
				const actions = document.createElement('div');
				actions.className = 'orion-message-actions';
				for (const action of message.actions) {
					const button = document.createElement('button');
					button.className = 'orion-message-action';
					button.type = 'button';
					button.dataset.orionAction = action.id;
					button.textContent = action.label;
					actions.appendChild(button);
				}
				elements.messagesEl.appendChild(actions);
			}
		}
		elements.messagesEl.scrollTop = elements.messagesEl.scrollHeight;
	}

	function clampPosition(left: number, top: number): { left: number; top: number } {
		const panelWidth = elements.panel?.offsetWidth || 420;
		const panelHeight = elements.panel?.offsetHeight || 640;
		return {
			left: Math.min(Math.max(12, left), Math.max(12, window.innerWidth - panelWidth - 12)),
			top: Math.min(Math.max(12, top), Math.max(12, window.innerHeight - panelHeight - 12)),
		};
	}

	function applyState(): void {
		if (!elements.launcher || !elements.panel) return;
		if (!state.enabled) {
			state.open = false;
			elements.launcher.hidden = true;
			elements.panel.hidden = true;
			renderMessages();
			saveOrionState(state);
			return;
		}

		const showPanel = state.open;
		elements.launcher.hidden = showPanel;
		elements.panel.hidden = !showPanel;
		elements.launcher.setAttribute('aria-expanded', showPanel ? 'true' : 'false');
		elements.panel.classList.toggle('is-expanded', Boolean(state.expanded));

		if (showPanel && state.position && window.innerWidth > 640) {
			const next = clampPosition(state.position.left, state.position.top);
			elements.panel.style.left = `${next.left}px`;
			elements.panel.style.top = `${next.top}px`;
			elements.panel.style.right = 'auto';
			elements.panel.style.bottom = 'auto';
		}

		renderMessages();
		saveOrionState(state);
	}

	function appendMessage(message: OrionMessage): void {
		const next = messages();
		next.push(message);
		state.messagesByPath[pathname] = next;
		saveOrionState(state);
		renderMessages();
	}

	function handleAction(action: OrionMessageAction['id']): void {
		const nextWorkflow = workflow();
		if (action === 'confirm_summary') {
			nextWorkflow.step = 'confirmed';
			state.workflowsByPath[pathname] = nextWorkflow;
			appendMessage(createConfirmedMessage(labels));
			return;
		}

		if (action === 'edit_summary') {
			nextWorkflow.step = 'collecting';
			state.workflowsByPath[pathname] = nextWorkflow;
			appendMessage(createEditMessage(labels));
		}
	}

	elements.launcher?.addEventListener('click', () => {
		state.open = true;
		applyState();
		elements.input?.focus();
	});

	elements.collapseButton?.addEventListener('click', () => {
		state.open = false;
		applyState();
	});

	elements.expandButton?.addEventListener('click', () => {
		state.expanded = !state.expanded;
		applyState();
	});

	elements.closeButton?.addEventListener('click', () => {
		state.open = false;
		applyState();
	});

	elements.clearButton?.addEventListener('click', () => {
		state.messagesByPath[pathname] = [createSeedMessage(context)];
		state.workflowsByPath[pathname] = defaultWorkflowState();
		if (elements.input) elements.input.value = '';
		applyState();
	});

	elements.form?.addEventListener('submit', (event) => {
		event.preventDefault();
		const text = elements.input?.value.trim() || '';
		if (!text) return;
		appendMessage({ role: 'user', text });
		const summary = buildLocalSummary(text);
		state.workflowsByPath[pathname] = {
			step: 'summary_ready',
			summary,
		};
		appendMessage(createSummaryMessage(summary, labels));
		if (elements.input) elements.input.value = '';
	});

	elements.messagesEl?.addEventListener('click', (event) => {
		const target = event.target as HTMLElement;
		const button = target.closest<HTMLButtonElement>('[data-orion-action]');
		if (!button) return;
		const action = button.dataset.orionAction as OrionMessageAction['id'] | undefined;
		if (action === 'confirm_summary' || action === 'edit_summary') {
			handleAction(action);
		}
	});

	let dragging = false;
	let dragOffset = { x: 0, y: 0 };

	elements.header?.addEventListener('pointerdown', (event) => {
		if (!elements.panel || window.innerWidth <= 640) return;
		const target = event.target as HTMLElement;
		if (target.closest('button')) return;
		const rect = elements.panel.getBoundingClientRect();
		dragging = true;
		dragOffset = {
			x: event.clientX - rect.left,
			y: event.clientY - rect.top,
		};
		elements.header?.setPointerCapture(event.pointerId);
	});

	elements.header?.addEventListener('pointermove', (event) => {
		if (!dragging || !elements.panel) return;
		const next = clampPosition(event.clientX - dragOffset.x, event.clientY - dragOffset.y);
		state.position = next;
		elements.panel.style.left = `${next.left}px`;
		elements.panel.style.top = `${next.top}px`;
		elements.panel.style.right = 'auto';
		elements.panel.style.bottom = 'auto';
	});

	elements.header?.addEventListener('pointerup', (event) => {
		if (!dragging) return;
		dragging = false;
		elements.header?.releasePointerCapture(event.pointerId);
		saveOrionState(state);
	});

	window.addEventListener('resize', () => {
		if (state.position && elements.panel && window.innerWidth > 640) {
			state.position = clampPosition(state.position.left, state.position.top);
		}
		applyState();
	});

	applyState();
}
