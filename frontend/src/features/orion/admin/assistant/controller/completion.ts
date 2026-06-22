import type { AssistantControllerStore } from './state';

function markWorkflowApplied(store: AssistantControllerStore): void {
	const currentWorkflow = store.workflow();
	store.setWorkflow({
		...currentWorkflow,
		step: 'applied',
		summary: null,
		proposal: null,
		draftSummary: null,
		draftProposal: null,
	});
}

export function handleSiteProfileSaveCompletion(
	store: AssistantControllerStore,
	searchParams: URLSearchParams,
): void {
	if (store.pathname !== '/admin/site-profile') return;
	if (searchParams.get('orion_site_profile_saved') !== '1') return;

	const currentWorkflow = store.workflow();
	if (currentWorkflow.domain !== 'site_profile' || currentWorkflow.step === 'applied') return;

	markWorkflowApplied(store);
	store.appendMessage({
		role: 'assistant',
		text: 'Site Profile saved. Let’s move to Branding and Theme in Step 02.',
		actions: [
			{
				id: 'route_to_step',
				label: store.labels.siteProfileContinueToSiteConfig,
				href: '/admin/site',
			},
		],
	});
}

export function handleSiteConfigSaveCompletion(
	store: AssistantControllerStore,
	searchParams: URLSearchParams,
): void {
	if (store.pathname !== '/admin/site') return;
	if (searchParams.get('orion_site_config_saved') !== '1') return;

	const currentWorkflow = store.workflow();
	if (currentWorkflow.domain !== 'site_config' || currentWorkflow.step === 'applied') return;

	markWorkflowApplied(store);
	store.appendMessage({
		role: 'assistant',
		text: 'Site Identity & Theme saved. Let’s move to Header & Navigation in Step 03.',
		actions: [
			{
				id: 'route_to_step',
				label: store.labels.siteConfigContinueToHeaderNav,
				href: '/admin/headerNav',
			},
		],
	});
}

export function handleSaveCompletions(
	store: AssistantControllerStore,
	searchParams: URLSearchParams,
): void {
	handleSiteProfileSaveCompletion(store, searchParams);
	handleSiteConfigSaveCompletion(store, searchParams);
}
