import { fallbackLabels } from '../context/labels';
import { resetMessagesForPath } from '../state/messages';
import { bindPanelDrag } from '../ui/drag';
import { getAssistantElements } from '../ui/elements';
import type { OrionMessageAction, OrionPageContext } from '../../../core/types';
import { createWorkflowForDomain, getSiteConfigCardByKey, workflowDomainForPath } from '../../../core/workflow';
import { handleSaveCompletions } from './completion';
import { handleAssistantAction, handleAssistantSubmit } from './dispatch';
import {
	createAssistantControllerStore,
	ORION_STATE_CHANGED_EVENT,
	saveOrionState,
} from './state';

function readJson<T>(value: string | undefined, fallback: T): T {
	if (!value) return fallback;
	try {
		return JSON.parse(value) as T;
	} catch {
		return fallback;
	}
}

const fallbackContext: OrionPageContext = {
	key: 'site_profile',
	step: 'Step 01',
	title: 'Site Profile',
	goal: 'Understand what kind of site we are building.',
	prompt: 'Tell me what kind of site we are building.',
	allowedActions: [],
};

function isSupportedMessageAction(action: string | undefined): action is OrionMessageAction['id'] {
	return (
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
	);
}

export function initOrionAssistant(root: HTMLElement): void {
	const context = readJson(root.dataset.pageContext, fallbackContext);
	const labels = readJson(root.dataset.labels, fallbackLabels);
	const pathname = root.dataset.pathname || window.location.pathname;
	const searchParams = new URLSearchParams(window.location.search);
	const elements = getAssistantElements(root);
	const store = createAssistantControllerStore({
		root,
		elements,
		pathname,
		context,
		labels,
	});

	elements.launcher?.addEventListener('click', () => {
		const state = store.getState();
		state.open = true;
		store.applyState();
		elements.input?.focus();
	});

	handleSaveCompletions(store, searchParams);

	elements.collapseButton?.addEventListener('click', () => {
		const state = store.getState();
		state.open = false;
		store.applyState();
	});

	elements.expandButton?.addEventListener('click', () => {
		const state = store.getState();
		state.expanded = !state.expanded;
		store.applyState();
	});

	elements.closeButton?.addEventListener('click', () => {
		const state = store.getState();
		state.open = false;
		store.applyState();
	});

	elements.clearButton?.addEventListener('click', () => {
		const state = store.getState();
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
		store.applyState();
	});

	elements.form?.addEventListener('submit', async (event) => {
		event.preventDefault();
		const text = elements.input?.value.trim() || '';
		if (!text) return;
		await handleAssistantSubmit(store, text);
		if (elements.input) elements.input.value = '';
	});

	elements.messagesEl?.addEventListener('click', (event) => {
		const target = event.target as HTMLElement;
		const button = target.closest<HTMLButtonElement>('[data-orion-action]');
		if (!button) return;
		const action = button.dataset.orionAction;
		if (isSupportedMessageAction(action)) {
			void handleAssistantAction(store, action);
		}
	});

	bindPanelDrag({
		elements,
		getState: store.getState,
		saveState() {
			saveOrionState(store.getState());
		},
		applyState: store.applyState,
	});

	window.addEventListener(ORION_STATE_CHANGED_EVENT, store.syncFromStoredState);
	window.addEventListener('storage', store.syncFromStoredState);
	window.addEventListener('focus', store.syncFromStoredState);

	store.applyState();
}
