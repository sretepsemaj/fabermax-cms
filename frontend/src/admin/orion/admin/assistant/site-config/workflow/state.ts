// Reading the current summary and moving the workflow between cards.
import { getSiteConfigCardByKey, type OrionSiteSummary } from '../../../../core/workflow/site-config';
import type { OrionWorkflowState } from '../../../../core/types';
import { isSiteSummary } from '../../state/guards';

export function currentSiteConfigSummary(
	workflow: OrionWorkflowState,
): OrionSiteSummary | null {
	if (isSiteSummary(workflow.summary)) return workflow.summary;
	const draftSummary = workflow.draftSummary ?? null;
	if (isSiteSummary(draftSummary)) return draftSummary;
	return null;
}

export function committedDraftWorkflow(
	workflow: OrionWorkflowState,
): OrionWorkflowState {
	return {
		...workflow,
		draftSummary: workflow.summary,
		draftProposal: workflow.proposal,
		summary: null,
		proposal: null,
	};
}

export function collectingWorkflow(
	workflow: OrionWorkflowState,
	activeCardKey: string,
): OrionWorkflowState {
	return {
		...workflow,
		step: 'collecting',
		activeCardKey,
	};
}

export function isRecord(value: unknown): value is Record<string, unknown> {
	return typeof value === 'object' && value !== null && !Array.isArray(value);
}

export function currentCardDraftForSummary(
	summary: OrionSiteSummary | null,
	cardKey: string | null | undefined,
): Record<string, unknown> | null {
	const card = getSiteConfigCardByKey(cardKey);
	if (!card) return null;
	const draft = card.draftFromSummary(summary);
	return isRecord(draft) ? draft : null;
}
