import { apiFetch } from '../../../../lib/api';
import { patchAdminSite } from '../../../site/admin/api';
import type {
	OrionSiteDecision,
	OrionSitePatchProposal,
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

type SitePatchData = {
	patch: OrionSitePatchProposal;
};

export async function summarizeSiteContext(
	message: string,
	currentSummary?: OrionSiteSummary | null,
	options: SiteDecisionOptions = {},
): Promise<OrionSiteSummary> {
	const data = await apiFetch<SiteSummaryData>('/orion/v1/site/summary', {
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
	const data = await apiFetch<SiteDecisionData>('/orion/v1/site/decide', {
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

export async function proposeSitePatch(
	message: string,
	currentSummary?: OrionSiteSummary | null,
): Promise<OrionSitePatchProposal> {
	const data = await apiFetch<SitePatchData>('/orion/v1/site/patch', {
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

export async function applySitePatch(patch: OrionSitePatchProposal): Promise<SiteSettings> {
	const payload = patch.metadata.site_settings_patch;
	return await patchAdminSite(
		payload && typeof payload === 'object' && !Array.isArray(payload)
			? payload as Partial<SiteSettings>
			: {},
	);
}
