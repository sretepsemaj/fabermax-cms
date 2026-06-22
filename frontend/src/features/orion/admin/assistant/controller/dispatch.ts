import { decideAdminHomeRoute } from '../../api';
import { getDomainController } from '../state/registry';
import type { OrionMessageAction } from '../../../core/types';
import {
	createWorkflowForDomain,
	isConfirmationIntent,
	isSiteConfigIntent,
} from '../../../core/workflow';
import { normalizeIntentText } from '../../../core/workflow/shared/text';
import type { AssistantControllerStore } from './state';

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

function focusSiteConfigCard(cardKey: string): void {
	window.dispatchEvent(
		new CustomEvent('orion:site-config-focus-card', {
			detail: { cardKey },
		}),
	);
}

function cardKeyForAction(
	store: AssistantControllerStore,
	action: OrionMessageAction['id'],
): string | null {
	if (action === 'switch_to_branding') return 'branding';
	if (action === 'switch_to_typography') return 'typography';
	if (action === 'switch_to_theme') return 'theme';
	if (action === 'switch_to_components') return 'components';
	if (action === 'switch_to_seo') return 'seo';
	if (action === 'edit_summary') {
		const activeCardKey = store.workflow().activeCardKey;
		return typeof activeCardKey === 'string' ? activeCardKey : null;
	}
	return null;
}

export async function handleAssistantAction(
	store: AssistantControllerStore,
	action: OrionMessageAction['id'],
): Promise<void> {
	if (action === 'start_step_01') {
		window.location.href = '/admin/site-profile';
		return;
	}

	if (action === 'route_to_step') {
		const latestRouteAction = [...store.messages()]
			.reverse()
			.flatMap((message) => message.actions ?? [])
			.find((messageAction) => messageAction.id === 'route_to_step' && messageAction.href);
		if (latestRouteAction?.href) {
			window.location.href = latestRouteAction.href;
		}
		return;
	}

	const nextWorkflow = store.workflow();
	const controller = getDomainController(nextWorkflow.domain);
	if (!controller) return;

	const handled = await controller.handleAction({
		action,
		workflow: nextWorkflow,
		labels: store.labels,
		pathname: store.pathname,
		setWorkflow(next) {
			store.setWorkflow(next);
		},
		appendMessage: store.appendMessage,
		updateVisibleWorkflowContext: store.updateVisibleWorkflowContext,
		state: store.getState(),
	});
	if (!handled) return;

	store.applyState();
	if (store.pathname !== '/admin/site') return;

	const cardKey = cardKeyForAction(store, action);
	if (cardKey) {
		focusSiteConfigCard(cardKey);
	}
}

export async function handleAssistantSubmit(
	store: AssistantControllerStore,
	text: string,
): Promise<void> {
	store.appendMessage({ role: 'user', text });

	const nextWorkflow = store.workflow();
	if (
		nextWorkflow.domain === 'site_profile' &&
		nextWorkflow.step === 'applied' &&
		isSiteConfigIntent(text)
	) {
		store.setWorkflow(createWorkflowForDomain('site_config'));
		store.appendMessage({
			role: 'assistant',
			text: `${store.labels.siteConfigStep}: ${store.labels.siteConfigTitle}

${store.labels.siteConfigTransition}

${store.labels.siteConfigPrompt}`,
		});
		store.updateVisibleWorkflowContext();
		return;
	}

	if (nextWorkflow.domain === 'site_profile' && nextWorkflow.step === 'confirmed') {
		if (isConfirmationIntent(text) || isExplicitSiteProfileApplyIntent(text)) {
			store.appendMessage({
				role: 'assistant',
				text: 'Your Site Profile draft is already loaded into the page. Review the settings below and use Save settings when you’re ready, then we can continue to Site Identity & Theme.',
			});
			return;
		}
	}

	if (nextWorkflow.domain === 'site_profile' && nextWorkflow.step === 'proposal_ready' && nextWorkflow.proposal) {
		if (isConfirmationIntent(text)) {
			store.appendMessage({
				role: 'assistant',
				text: 'The Site Profile is ready to review. Use Apply site profile when you want me to apply it, or choose an edit action to change a section first.',
			});
			return;
		}

		if (isExplicitSiteProfileApplyIntent(text)) {
			store.appendMessage({
				role: 'assistant',
				text: 'The Site Profile is ready. Use Apply site profile when you want me to apply it, or choose an edit action to revise a section first.',
			});
			return;
		}
	}

	if (nextWorkflow.domain === 'site_config' && nextWorkflow.step === 'confirmed') {
		if (isConfirmationIntent(text)) {
			store.appendMessage({
				role: 'assistant',
				text: 'Your Site Identity & Theme draft is already loaded into the page. Review it carefully, then use the SAVE SETTINGS button at the bottom of the page when you’re ready to continue to Step 03: Header & Navigation.',
			});
			return;
		}
	}

	if (isConfirmationIntent(text)) {
		if ((nextWorkflow.step === 'summary_ready' || nextWorkflow.step === 'collecting') && nextWorkflow.summary) {
			await handleAssistantAction(store, 'confirm_summary');
			return;
		}
	}

	try {
		const activeWorkflow = store.workflow();
		if (activeWorkflow.domain === 'admin_home') {
			const decision = await decideAdminHomeRoute(text);
			store.appendMessage({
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
			return;
		}

		const controller = getDomainController(activeWorkflow.domain);
		if (!controller) return;

		await controller.handleSubmit({
			text,
			workflow: activeWorkflow,
			labels: store.labels,
			pathname: store.pathname,
			setWorkflow(next) {
				store.setWorkflow(next);
			},
			appendMessage: store.appendMessage,
		});
	} catch (error) {
		const activeWorkflow = store.workflow();
		console.error(`[orion] ${activeWorkflow.domain} summary failed`, error);
		store.appendMessage({
			role: 'assistant',
			text: store.labels.summaryError,
		});
	}
}
