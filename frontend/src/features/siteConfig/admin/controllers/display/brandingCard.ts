import { removeMessageByReplaceKey, upsertMessageAtPath } from '../../../../orion/admin/assistant/messages';
import { loadOrionState, saveOrionState } from '../../../../orion/core/storage';
import { createWorkflowHandoffMessage } from '../../../../orion/core/workflow/shared/handoff';
import { createWorkflowForDomain } from '../../../../orion/core/workflow/state';
import type { SiteConfigDisplayRuntime } from './types';
import { emptySiteConfigSummary, isRecord, isSiteConfigSummary } from './shared';

export function bindBrandingCardController(runtime: SiteConfigDisplayRuntime): void {
	const { elements, root } = runtime;
	const typographyCard = root.querySelector<HTMLElement>('.site-config-typography-card');

	elements.applyButton?.addEventListener('click', () => {
		const state = loadOrionState();
		const pathname = '/admin/site';
		const currentWorkflow = state.workflowsByPath[pathname];
		const workflow =
			currentWorkflow?.domain === 'site_config'
				? currentWorkflow
				: createWorkflowForDomain('site_config');
		const baseSummary =
			(isSiteConfigSummary(workflow.draftSummary) ? workflow.draftSummary : null) ??
			(isSiteConfigSummary(workflow.summary) ? workflow.summary : null) ??
			emptySiteConfigSummary();
		const siteName = elements.siteNameInput?.value.trim() || 'My Site';
		const logoPath = elements.logoPathInput?.value.trim() || '';
		const logoAltText = elements.logoAltTextInput?.value.trim() || '';

		state.workflowsByPath[pathname] = {
			...workflow,
			domain: 'site_config',
			step: 'collecting',
			activeCardKey: 'typography',
			summary: null,
			proposal: null,
			draftSummary: {
				...baseSummary,
				site_name: siteName,
				logo_path: logoPath,
				logo_alt_text: logoAltText,
				model_input: {
					...(isRecord(baseSummary.model_input) ? baseSummary.model_input : {}),
					card_key: 'branding',
					card_summary: {
						site_name: siteName,
						logo_path: logoPath,
						logo_alt_text: logoAltText,
					},
				},
			},
			draftProposal: workflow.draftProposal ?? null,
		};

		upsertMessageAtPath(
			state,
			pathname,
			createWorkflowHandoffMessage({
				scope: 'card',
				headline: 'Branding applied. Next, choose the site typography.',
				body: 'This card sets the primary font, plus optional brand and nav fonts. Blank brand or nav fonts inherit the primary font.',
				actions: [
					{
						id: 'switch_to_branding',
						label: runtime.labels.goBack,
					},
				],
				replaceKey: 'site-config-card-handoff',
			}),
		);
		removeMessageByReplaceKey(state, pathname, 'site-config-card-entry');
		saveOrionState(state);
		typographyCard?.scrollIntoView({
			behavior: 'smooth',
			block: 'center',
		});
	});
}
