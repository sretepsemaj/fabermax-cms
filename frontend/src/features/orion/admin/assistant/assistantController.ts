import { createSiteTransitionMessage } from '../../core/messages';
import { decideAdminHomeRoute } from '../api';
import { renderOrionMessageActions } from './render/actionRenderer';
import { renderOrionMessage } from './render/messageRenderer';
import { contextForDomain, updateVisibleContext } from './stepPromptContext';
import { bindPanelDrag } from './drag';
import { getAssistantElements } from './elements';
import { fallbackLabels } from './labels';
import { appendMessageForPath, messagesForPath, resetMessagesForPath } from './messages';
import { loadContactPageContext, readPageIdFromPathname } from './cmsPageContext';
import { applyPanelVisibility } from './panel';
import { contactPageStep } from './steps/contactPageStep';
import { siteConfigStep } from './steps/siteConfigStep';
import { siteProfileStep } from './steps/siteProfileStep';
import { loadOrionState, saveOrionState } from '../../core/storage';
import type {
	OrionMessage,
	OrionMessageAction,
	OrionPageContext,
	OrionWorkflowState,
} from '../../core/types';
import {
	createWorkflowForDomain,
	isConfirmationIntent,
	isSiteConfigIntent,
	workflowDomainForPath,
} from '../../core/workflow';

function readJson<T>(value: string | undefined, fallback: T): T {
	if (!value) return fallback;
	try {
		return JSON.parse(value) as T;
	} catch {
		return fallback;
	}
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

	const context = readJson(root.dataset.pageContext, fallbackContext);
	const labels = readJson(root.dataset.labels, fallbackLabels);
	const pathname = root.dataset.pathname || window.location.pathname;
	const elements = getAssistantElements(root);
	let state = loadOrionState();

	function normalizeWorkflow(existing: OrionWorkflowState | undefined): OrionWorkflowState | null {
		if (!existing) return null;
		if (existing.domain === 'admin_home' || existing.domain === 'site_profile' || existing.domain === 'site' || existing.domain === 'contact_page') return existing;
		return {
			...existing,
			domain: 'admin_home',
			proposal: existing.proposal ?? null,
		};
	}

	function workflow(): OrionWorkflowState {
		const existing = state.workflowsByPath[pathname];
		const normalized = normalizeWorkflow(existing);
		const desiredDomain = workflowDomainForPath(pathname);
		if (normalized && normalized.domain !== desiredDomain) {
			const next = createWorkflowForDomain(desiredDomain);
			state.workflowsByPath[pathname] = next;
			return next;
		}
		if (normalized) {
			state.workflowsByPath[pathname] = normalized;
			return normalized;
		}
		const next = createWorkflowForDomain(desiredDomain);
		state.workflowsByPath[pathname] = next;
		return next;
	}

	function updateVisibleWorkflowContext(): void {
		updateVisibleContext(root, contextForDomain(workflow().domain, context, labels));
	}

	function messages(): OrionMessage[] {
		return messagesForPath(state, pathname, context);
	}

	function renderMessages(): void {
		if (!elements.messagesEl) return;
		elements.messagesEl.innerHTML = '';
		for (const message of messages()) {
			elements.messagesEl.appendChild(renderOrionMessage(message));
			if (message.actions?.length) {
				elements.messagesEl.appendChild(renderOrionMessageActions(message.actions));
			}
		}
		elements.messagesEl.scrollTop = elements.messagesEl.scrollHeight;
	}

	function applyState(): void {
		applyPanelVisibility(elements, state);
		updateVisibleWorkflowContext();
		renderMessages();
		saveOrionState(state);
	}

	function appendMessage(message: OrionMessage): void {
		appendMessageForPath(state, pathname, context, message);
		saveOrionState(state);
		renderMessages();
	}

	async function handleAction(action: OrionMessageAction['id']): Promise<void> {
		if (action === 'start_step_01') {
			window.location.href = '/admin/site-profile';
			return;
		}

		if (action === 'route_to_step') {
			const latestRouteAction = [...messages()]
				.reverse()
				.flatMap((message) => message.actions ?? [])
				.find((messageAction) => messageAction.id === 'route_to_step' && messageAction.href);
			if (latestRouteAction?.href) {
				window.location.href = latestRouteAction.href;
			}
			return;
		}

		const nextWorkflow = workflow();
		if (nextWorkflow.domain === 'site_profile') {
			const handled = await siteProfileStep.handleAction({
				action,
				workflow: nextWorkflow,
				labels,
				setWorkflow(next) {
					state.workflowsByPath[pathname] = next;
				},
				appendMessage,
				onApplied() {
					state.workflowsByPath[pathname] = createWorkflowForDomain('site');
					appendMessage(createSiteTransitionMessage(labels));
					updateVisibleWorkflowContext();
				},
			});
			if (handled) return;
		}

		if (nextWorkflow.domain === 'site') {
			const handled = await siteConfigStep.handleAction({
				action,
				workflow: nextWorkflow,
				labels,
				setWorkflow(next) {
					state.workflowsByPath[pathname] = next;
				},
				appendMessage,
			});
			if (handled) return;
		}

		if (nextWorkflow.domain === 'contact_page') {
			const handled = await contactPageStep.handleAction({
				action,
				workflow: nextWorkflow,
				labels,
				pageId: readPageIdFromPathname(pathname),
				setWorkflow(next) {
					state.workflowsByPath[pathname] = next;
				},
				appendMessage,
			});
			if (handled) return;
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
		resetMessagesForPath(state, pathname, context);
		state.workflowsByPath[pathname] = createWorkflowForDomain(workflowDomainForPath(pathname));
		if (elements.input) elements.input.value = '';
		applyState();
	});

	elements.form?.addEventListener('submit', async (event) => {
		event.preventDefault();
		const text = elements.input?.value.trim() || '';
		if (!text) return;
		appendMessage({ role: 'user', text });

		const nextWorkflow = workflow();
		if (
			nextWorkflow.domain === 'site_profile' &&
			nextWorkflow.step === 'applied' &&
			isSiteConfigIntent(text)
		) {
			state.workflowsByPath[pathname] = createWorkflowForDomain('site');
			appendMessage(createSiteTransitionMessage(labels));
			updateVisibleWorkflowContext();
			if (elements.input) elements.input.value = '';
			return;
		}

		if (isConfirmationIntent(text)) {
			if (nextWorkflow.step === 'proposal_ready' && nextWorkflow.proposal) {
				await handleAction('apply_proposal');
				if (elements.input) elements.input.value = '';
				return;
			}

			if ((nextWorkflow.step === 'summary_ready' || nextWorkflow.step === 'collecting') && nextWorkflow.summary) {
				await handleAction('confirm_summary');
				if (elements.input) elements.input.value = '';
				return;
			}
		}

		try {
			const activeWorkflow = workflow();
			if (activeWorkflow.domain === 'admin_home') {
				const decision = await decideAdminHomeRoute(text);
				appendMessage({
					role: 'assistant',
					text: decision.answer || 'I can help explain the setup steps, or we can start with Step 01: Site Profile.',
					actions: decision.offer_route && decision.route
						? [
							{
								id: 'route_to_step',
								label: decision.action_label || 'Open step',
								href: decision.route,
							},
						]
						: undefined,
				});
				if (elements.input) elements.input.value = '';
				return;
			}

			if (activeWorkflow.domain === 'site_profile') {
				await siteProfileStep.handleSubmit({
					text,
					workflow: activeWorkflow,
					labels,
					setWorkflow(next) {
						state.workflowsByPath[pathname] = next;
					},
					appendMessage,
				});
				if (elements.input) elements.input.value = '';
				return;
			}

			if (activeWorkflow.domain === 'site') {
				await siteConfigStep.handleSubmit({
					text,
					workflow: activeWorkflow,
					labels,
					setWorkflow(next) {
						state.workflowsByPath[pathname] = next;
					},
					appendMessage,
				});
				if (elements.input) elements.input.value = '';
				return;
			}

			if (activeWorkflow.domain === 'contact_page') {
				await contactPageStep.handleSubmit({
					text,
					workflow: activeWorkflow,
					labels,
					pageContext: await loadContactPageContext(pathname),
					setWorkflow(next) {
						state.workflowsByPath[pathname] = next;
					},
					appendMessage,
				});
				if (elements.input) elements.input.value = '';
				return;
			}
		} catch (error) {
			const activeWorkflow = workflow();
			console.error(`[orion] ${activeWorkflow.domain} summary failed`, error);
			appendMessage({
				role: 'assistant',
				text: labels.summaryError,
			});
		}
		if (elements.input) elements.input.value = '';
	});

	elements.messagesEl?.addEventListener('click', (event) => {
		const target = event.target as HTMLElement;
		const button = target.closest<HTMLButtonElement>('[data-orion-action]');
		if (!button) return;
		const action = button.dataset.orionAction as OrionMessageAction['id'] | undefined;
		if (
			action === 'confirm_summary' ||
			action === 'edit_summary' ||
			action === 'apply_proposal' ||
			action === 'start_step_01' ||
			action === 'route_to_step' ||
			action === 'switch_to_branding' ||
			action === 'switch_to_typography' ||
			action === 'switch_to_theme' ||
			action === 'switch_to_components' ||
			action === 'switch_to_seo'
		) {
			void handleAction(action);
		}
	});

	bindPanelDrag({
		elements,
		state,
		saveState() {
			saveOrionState(state);
		},
		applyState,
	});

	applyState();
}
