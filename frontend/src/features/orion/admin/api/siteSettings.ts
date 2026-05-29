import { apiFetch } from '../../../../lib/api';
import type {
	OrionSiteDecision,
	OrionSiteProposal,
	OrionSiteSummary,
} from '../../core/workflow/siteSettings';
import type { SiteSettings } from '../../../site/core/types';

type SiteSummaryData = {
	summary: OrionSiteSummary;
};

type SiteDecisionData = {
	decision: OrionSiteDecision;
};

type SiteProposalData = {
	proposal: OrionSiteProposal;
};

export async function summarizeSiteContext(
	message: string,
	currentSummary?: OrionSiteSummary | null,
): Promise<OrionSiteSummary> {
	const data = await apiFetch<SiteSummaryData>('/orion/v1/site/summary', {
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

export async function decideSiteRoute(
	message: string,
	currentDraft?: OrionSiteSummary | null,
): Promise<OrionSiteDecision> {
	const data = await apiFetch<SiteDecisionData>('/orion/v1/site/decide', {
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

export async function proposeSite(summary: OrionSiteSummary): Promise<OrionSiteProposal> {
	const data = await apiFetch<SiteProposalData>('/orion/v1/site/proposal', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
		},
		body: JSON.stringify({ summary }),
	});

	return data.proposal;
}

export async function applySiteProposal(proposal: OrionSiteProposal): Promise<SiteSettings> {
	return await apiFetch<SiteSettings>('/orion/v1/site/apply', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
		},
		body: JSON.stringify({ proposal }),
	});
}
