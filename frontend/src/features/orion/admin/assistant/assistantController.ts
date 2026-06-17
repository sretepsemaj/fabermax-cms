import { decideAdminHomeRoute } from '../api';
import { renderOrionMessage } from './render/messageRenderer';
import { contextForDomain, updateVisibleContext } from './stepPromptContext';
import { bindPanelDrag } from './drag';
import { getDomainController } from './domainRegistry';
import { getAssistantElements } from './elements';
import { fallbackLabels } from './labels';
import { appendMessageForPath, createSiteTransitionMessage, messagesForPath, resetMessagesForPath } from './messages';
import { applyPanelVisibility } from './panel';
import { ORION_STATE_CHANGED_EVENT, loadOrionState, saveOrionState } from '../../core/storage';
import type {
	OrionMessage,
	OrionMessageAction,
	OrionPageContext,
	OrionWorkflowState,
} from '../../core/types';
import {
	createWorkflowForDomain,
	getSiteConfigCardByKey,
	isConfirmationIntent,
	isSiteConfigIntent,
	workflowDomainForPath,
} from '../../core/workflow';
import { normalizeIntentText } from '../../core/workflow/shared/text';

function readJson<T>(value: string | undefined, fallback: T): T {
	if (!value) return fallback;
	try {
		return JSON.parse(value) as T;
	} catch {
		return fallback;
	}
}

type LegacyWorkflowState = Omit<OrionWorkflowState, 'domain'> & {
	domain: OrionWorkflowState['domain'] | 'site';
};

function isCurrentWorkflowDomain(
	domain: LegacyWorkflowState['domain'],
): domain is OrionWorkflowState['domain'] {
	return domain === 'admin_home' || domain === 'site_profile' || domain === 'site_config' || domain === 'contact_page';
}

function isExplicitSiteProfileApplyIntent(text: string): boolean {
	const normalized = normalizeIntentText(text);
	if (!normalized) return false;

	return [
		'save site profile',
		'save the site profile',
		'apply site profile',
		'apply the site profile',
	].includes(normalized);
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
	const searchParams = new URLSearchParams(window.location.search);
	const elements = getAssistantElements(root);
	let state = loadOrionState();

	function normalizeWorkflow(existing: LegacyWorkflowState | undefined): OrionWorkflowState | null {
		if (!existing) return null;
		if (existing.domain === 'site') {
			return {
				...existing,
				domain: 'site_config',
			};
		}
		if (isCurrentWorkflowDomain(existing.domain)) {
			return {
				...existing,
				domain: existing.domain,
			};
		}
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

	function handleSiteProfileSaveCompletion(): void {
		if (pathname !== '/admin/site-profile') return;
		if (searchParams.get('orion_site_profile_saved') !== '1') return;

		const currentWorkflow = workflow();
		if (currentWorkflow.domain !== 'site_profile' || currentWorkflow.step === 'applied') return;

		state.workflowsByPath[pathname] = {
			...currentWorkflow,
			step: 'applied',
			summary: null,
			proposal: null,
			draftSummary: null,
			draftProposal: null,
		};

		appendMessage({
			role: 'assistant',
			text: 'Site Profile saved. Let’s move to Branding and Theme in Step 02.',
			actions: [
				{
					id: 'route_to_step',
					label: labels.siteProfileContinueToSiteConfig,
					href: '/admin/site',
				},
			],
		});
	}

	function handleSiteConfigSaveCompletion(): void {
		if (pathname !== '/admin/site') return;
		if (searchParams.get('orion_site_config_saved') !== '1') return;

		const currentWorkflow = workflow();
		if (currentWorkflow.domain !== 'site_config' || currentWorkflow.step === 'applied') return;

		state.workflowsByPath[pathname] = {
			...currentWorkflow,
			step: 'applied',
			summary: null,
			proposal: null,
			draftSummary: null,
			draftProposal: null,
		};

		appendMessage({
			role: 'assistant',
			text: 'Site Identity & Theme saved. Let’s move to Header & Navigation in Step 03.',
			actions: [
				{
					id: 'route_to_step',
					label: labels.siteConfigContinueToHeaderNav,
					href: '/admin/headerNav',
				},
			],
		});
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
		const controller = getDomainController(nextWorkflow.domain);
		if (controller) {
			const handled = await controller.handleAction({
				action,
				workflow: nextWorkflow,
				labels,
				pathname,
				setWorkflow(next) {
					state.workflowsByPath[pathname] = next;
				},
				appendMessage,
				updateVisibleWorkflowContext,
				state,
			});
			if (handled) {
				applyState();
				if (pathname === '/admin/site') {
					let cardKey: string | null = null;
					if (action === 'switch_to_branding') cardKey = 'branding';
					if (action === 'switch_to_typography') cardKey = 'typography';
					if (action === 'switch_to_theme') cardKey = 'theme';
					if (action === 'switch_to_components') cardKey = 'components';
					if (action === 'switch_to_seo') cardKey = 'seo';
					if (action === 'edit_summary') {
						const activeCardKey = workflow().activeCardKey;
						cardKey = typeof activeCardKey === 'string' ? activeCardKey : null;
					}
					if (cardKey) {
						window.dispatchEvent(
							new CustomEvent('orion:site-config-focus-card', {
								detail: { cardKey },
							}),
						);
					}
				}
				return;
			}
		}
	}

	elements.launcher?.addEventListener('click', () => {
		state.open = true;
		applyState();
		elements.input?.focus();
	});

	handleSiteProfileSaveCompletion();
	handleSiteConfigSaveCompletion();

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
		const domain = workflowDomainForPath(pathname);
		state.workflowsByPath[pathname] = createWorkflowForDomain(domain);
		if (pathname === '/admin/site') {
			const brandingCard = getSiteConfigCardByKey('branding');
			state.messagesByPath[pathname] = [
				{
					role: 'assistant',
					text: brandingCard?.entryMessage || 'We’re back on Branding. This card controls the site name, optional logo path, and optional logo alt text.',
					replaceKey: 'site-config-card-entry',
				},
			];
			window.dispatchEvent(
				new CustomEvent('orion:site-config-focus-card', {
					detail: { cardKey: 'branding' },
				}),
			);
		} else {
			resetMessagesForPath(state, pathname, context);
		}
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
			state.workflowsByPath[pathname] = createWorkflowForDomain('site_config');
			appendMessage(createSiteTransitionMessage(labels));
			updateVisibleWorkflowContext();
			if (elements.input) elements.input.value = '';
			return;
		}

		if (nextWorkflow.domain === 'site_profile' && nextWorkflow.step === 'confirmed') {
			if (isConfirmationIntent(text) || isExplicitSiteProfileApplyIntent(text)) {
				appendMessage({
					role: 'assistant',
					text: 'Your Site Profile draft is already loaded into the page. Review the settings below and use Save settings when you’re ready, then we can continue to Site Identity & Theme.',
				});
				if (elements.input) elements.input.value = '';
				return;
			}
		}

		if (nextWorkflow.domain === 'site_profile' && nextWorkflow.step === 'proposal_ready' && nextWorkflow.proposal) {
			if (isConfirmationIntent(text)) {
				appendMessage({
					role: 'assistant',
					text: 'The Site Profile is ready to review. Use Apply site profile when you want me to apply it, or choose an edit action to change a section first.',
				});
				if (elements.input) elements.input.value = '';
				return;
			}

			if (isExplicitSiteProfileApplyIntent(text)) {
				appendMessage({
					role: 'assistant',
					text: 'The Site Profile is ready. Use Apply site profile when you want me to apply it, or choose an edit action to revise a section first.',
				});
				if (elements.input) elements.input.value = '';
				return;
			}
		}

		if (nextWorkflow.domain === 'site_config' && nextWorkflow.step === 'confirmed') {
			if (isConfirmationIntent(text)) {
				appendMessage({
					role: 'assistant',
					text: 'Your Site Identity & Theme draft is already loaded into the page. Review it carefully, then use the SAVE SETTINGS button at the bottom of the page when you’re ready to continue to Step 03: Header & Navigation.',
				});
				if (elements.input) elements.input.value = '';
				return;
			}
		}

		if (isConfirmationIntent(text)) {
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
					actions: decision.offer_navigation && decision.route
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

			const controller = getDomainController(activeWorkflow.domain);
			if (controller) {
				await controller.handleSubmit({
					text,
					workflow: activeWorkflow,
					labels,
					pathname,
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
			action === 'edit_site_profile_site_type' ||
			action === 'edit_site_profile_starter_pages' ||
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

	const syncFromStoredState = (): void => {
		state = loadOrionState();
		applyPanelVisibility(elements, state);
		updateVisibleWorkflowContext();
		renderMessages();
	};

	window.addEventListener(ORION_STATE_CHANGED_EVENT, syncFromStoredState);
	window.addEventListener('storage', syncFromStoredState);
	window.addEventListener('focus', syncFromStoredState);

	applyState();
}
