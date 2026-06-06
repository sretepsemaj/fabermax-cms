import { apiFetch } from '../../../../lib/api';
import type {
	OrionSiteProfileDecision,
	OrionSiteProfilePostProposalResult,
	OrionSiteProfileProposal,
	OrionSummary,
} from '../../core/workflow/siteProfile';
import type { SiteProfile } from '../../../siteProfile/core/types';

type SiteProfileDecisionData = {
	decision: OrionSiteProfileDecision;
};

type SiteProfilePostProposalData = OrionSiteProfilePostProposalResult;

type SiteProfileProposalData = {
	proposal: OrionSiteProfileProposal;
};

type SiteProfileDecisionOptions = {
	cardKey?: string | null;
	currentCardDraft?: Record<string, unknown> | null;
};

export async function decideSiteProfileRoute(
	message: string,
	currentDraft?: OrionSummary | null,
	options: SiteProfileDecisionOptions = {},
): Promise<OrionSiteProfileDecision> {
	const data = await apiFetch<SiteProfileDecisionData>('/orion/v1/site-profile/decide', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
		},
		body: JSON.stringify({
			message,
			current_draft: currentDraft ?? null,
			card_key: options.cardKey ?? null,
			current_card_draft: options.currentCardDraft ?? null,
		}),
	});

	return data.decision;
}

export async function postSiteProfileProposal(
	message: string,
	currentSummary?: OrionSummary | null,
	options: SiteProfileDecisionOptions = {},
): Promise<OrionSiteProfilePostProposalResult> {
	return await apiFetch<SiteProfilePostProposalData>('/orion/v1/site-profile/post-proposal', {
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

export async function proposeSiteProfile(summary: OrionSummary): Promise<OrionSiteProfileProposal> {
	const data = await apiFetch<SiteProfileProposalData>('/orion/v1/site-profile/proposal', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
		},
		body: JSON.stringify({ summary }),
	});

	return data.proposal;
}

export async function applySiteProfileProposal(proposal: OrionSiteProfileProposal): Promise<SiteProfile> {
	return await apiFetch<SiteProfile>('/orion/v1/site-profile/apply', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
		},
		body: JSON.stringify({ proposal }),
	});
}
