import { apiFetch } from '../../../../lib/api';
import type {
	OrionSiteProfileDecision,
	OrionSiteProfileProposal,
	OrionSummary,
} from '../../core/workflow/siteProfile';
import type { SiteProfile } from '../../../siteProfile/core/types';

type SiteProfileSummaryData = {
	summary: OrionSummary;
};

type SiteProfileProposalData = {
	proposal: OrionSiteProfileProposal;
};

type SiteProfileDecisionData = {
	decision: OrionSiteProfileDecision;
};

export async function summarizeSiteProfileContext(
	message: string,
	currentSummary?: OrionSummary | null,
): Promise<OrionSummary> {
	const data = await apiFetch<SiteProfileSummaryData>('/orion/v1/site-profile/summary', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
		},
		body: JSON.stringify({
			message,
			current_summary: currentSummary ?? null,
		}),
	});

	return data.summary;
}

export async function decideSiteProfileRoute(
	message: string,
	currentDraft?: OrionSummary | null,
): Promise<OrionSiteProfileDecision> {
	const data = await apiFetch<SiteProfileDecisionData>('/orion/v1/site-profile/decide', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
		},
		body: JSON.stringify({
			message,
			current_draft: currentDraft ?? null,
		}),
	});

	return data.decision;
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
