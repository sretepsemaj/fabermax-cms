import { removeMessageByReplaceKey, removeMessagesAtPath, upsertMessageAtPath } from '../../../../orion/admin/assistant/state/messages';
import { loadOrionState, saveOrionState } from '../../../../orion/core/storage';
import { createWorkflowHandoffMessage } from '../../../../orion/core/workflow/shared/handoff';
import { createWorkflowForDomain } from '../../../../orion/core/workflow/state';
import type { SiteConfigDisplayRuntime } from './types';
import { scrollToSiteConfigCard } from './elements';
import { committedSiteConfigSummary, isRecord, siteConfigSummaryFromSite } from './summary';

const PALETTE_FIELD = {
	page_bg: 'background',
	page_panel: 'surface',
	page_text: 'text',
	page_text_muted: 'soft_text',
	button_bg: 'brand',
};

export function bindThemeCardController(runtime: SiteConfigDisplayRuntime): void {
	const { elements, root } = runtime;

	elements.themeApplyButton?.addEventListener('click', () => {
		const state = loadOrionState();
		const pathname = '/admin/site';
		const currentWorkflow = state.workflowsByPath[pathname];
		const workflow =
			currentWorkflow?.domain === 'site_config'
				? currentWorkflow
				: createWorkflowForDomain('site_config');
		const baseSummary =
			currentWorkflow?.domain === 'site_config' && currentWorkflow.draftSummary
				? committedSiteConfigSummary(currentWorkflow.draftSummary)
				: siteConfigSummaryFromSite(runtime.savedSite);
		// Page and button colors live in the palette circles now; keys with no field are left out.
		const themeSummary = Object.fromEntries(Object.entries(PALETTE_FIELD).flatMap(([key, name]) => {
			const field = root.querySelector<HTMLInputElement>(`[name="palette_${name}"]`);
			return field ? [[key, field.value.trim()]] : [];
		}));

		state.workflowsByPath[pathname] = {
			...workflow,
			domain: 'site_config',
			step: 'collecting',
			activeCardKey: 'seo',
			summary: null,
			proposal: null,
			draftSummary: {
				...baseSummary,
				...themeSummary,
				model_input: {
					...(isRecord(baseSummary.model_input) ? baseSummary.model_input : {}),
					card_key: 'theme',
					card_summary: {
						primary_color: baseSummary.primary_color,
						accent_color: baseSummary.accent_color,
						theme_mode: baseSummary.theme_mode,
						...themeSummary,
					},
				},
			},
			draftProposal: null,
		};

		removeMessagesAtPath(
			state,
			pathname,
			(message) =>
				Boolean(message.review) &&
				Boolean(message.actions?.some((messageAction) => messageAction.id === 'edit_summary')),
		);
		removeMessageByReplaceKey(state, pathname, 'site-config-theme-handoff');
		upsertMessageAtPath(
			state,
			pathname,
			createWorkflowHandoffMessage({
				scope: 'card',
				headline: 'Palette applied. Next, review the search defaults.',
				body: 'Save settings to keep your changes.',
				actions: [
					{
						id: 'switch_to_theme',
						label: runtime.labels.goBack,
					},
				],
				replaceKey: 'site-config-theme-handoff',
			}),
		);
		removeMessageByReplaceKey(state, pathname, 'site-config-card-entry');
		saveOrionState(state);
		scrollToSiteConfigCard(root, 'seo');
	});
}
