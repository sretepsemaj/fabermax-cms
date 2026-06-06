import { apiFetch } from '../../../../lib/api';
import type {
	OrionSiteDecision,
	OrionSitePostProposalResult,
	OrionSiteProposal,
	OrionSiteSummary,
} from '../../core/workflow/siteConfig';

type SiteDecisionData = {
	decision: OrionSiteDecision;
};

type SitePostProposalData = OrionSitePostProposalResult;

export async function postSiteConfigProposal(
	message: string,
	currentSummary?: OrionSiteSummary | null,
	options: SiteDecisionOptions = {},
): Promise<OrionSitePostProposalResult> {
	return await apiFetch<SitePostProposalData>('/orion/v1/site-config/post-proposal', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
		},
		body: JSON.stringify({
			message,
			current_summary: currentSummary ?? null,
			card_key: options.cardKey ?? null,
			current_card_draft: options.currentCardDraft ?? null,
		}),
	});
}

type SiteDecisionOptions = {
	cardKey?: string | null;
	currentCardDraft?: Record<string, unknown> | null;
	savedCardValues?: Record<string, unknown> | null;
};

export async function decideSiteRoute(
	message: string,
	currentDraft?: OrionSiteSummary | null,
	options: SiteDecisionOptions = {},
): Promise<OrionSiteDecision> {
	const data = await apiFetch<SiteDecisionData>('/orion/v1/site-config/decide', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
		},
		body: JSON.stringify({
			message,
			current_draft: currentDraft ?? null,
			card_key: options.cardKey ?? null,
			current_card_draft: options.currentCardDraft ?? null,
			saved_card_values: options.savedCardValues ?? null,
		}),
	});

	return data.decision;
}

export async function applySiteProposal(proposal: OrionSiteProposal): Promise<unknown> {
	return await apiFetch<unknown>('/orion/v1/site-config/apply', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
		},
		body: JSON.stringify({ proposal }),
	});
}
