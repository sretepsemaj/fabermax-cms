import { apiFetch } from '../../../../lib/api';
import type {
	OrionSiteDecision,
	OrionSitePatchProposal,
	OrionSiteProposal,
	OrionSiteSummary,
} from '../../core/workflow/siteConfig';
import type { SiteConfig } from '../../../siteConfig/core/types';

type SiteSummaryData = {
	summary: OrionSiteSummary;
};

type SiteDecisionData = {
	decision: OrionSiteDecision;
};

type SiteProposalData = {
	proposal: OrionSiteProposal;
};

type SitePatchData = {
	patch: OrionSitePatchProposal;
};

export async function summarizeSiteContext(
	message: string,
	currentSummary?: OrionSiteSummary | null,
	options: SiteDecisionOptions = {},
): Promise<OrionSiteSummary> {
	const data = await apiFetch<SiteSummaryData>('/orion/v1/site-config/summary', {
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

	return data.summary;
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

export async function proposeSite(summary: OrionSiteSummary): Promise<OrionSiteProposal> {
	const data = await apiFetch<SiteProposalData>('/orion/v1/site-config/proposal', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
		},
		body: JSON.stringify({ summary }),
	});

	return data.proposal;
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

export async function proposeSitePatch(
	message: string,
	currentSummary?: OrionSiteSummary | null,
): Promise<OrionSitePatchProposal> {
	const data = await apiFetch<SitePatchData>('/orion/v1/site-config/patch', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
		},
		body: JSON.stringify({
			message,
			current_summary: currentSummary ?? null,
		}),
	});

	return data.patch;
}

export async function applySitePatch(patch: OrionSitePatchProposal): Promise<SiteConfig> {
	return await apiFetch<SiteConfig>('/orion/v1/site-config/patch/apply', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
		},
		body: JSON.stringify({ patch }),
	});
}
