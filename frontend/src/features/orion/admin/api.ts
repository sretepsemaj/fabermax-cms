import { apiFetch } from '../../../lib/api';
import type { OrionSiteProfileProposal, OrionSiteProposal, OrionSiteSummary, OrionSummary } from '../core/types';
import type { SiteProfile } from '../../siteProfile/core/types';
import type { SiteSettings } from '../../site/core/types';

type SiteProfileSummaryData = {
	summary: OrionSummary;
};

type SiteProfileProposalData = {
	proposal: OrionSiteProfileProposal;
};

type SiteSummaryData = {
	summary: OrionSiteSummary;
};

type SiteProposalData = {
	proposal: OrionSiteProposal;
};

export async function summarizeSiteProfileContext(message: string): Promise<OrionSummary> {
	const data = await apiFetch<SiteProfileSummaryData>('/orion/v1/site-profile/summary', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
		},
		body: JSON.stringify({ message }),
	});

	return data.summary;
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

export async function summarizeSiteContext(message: string): Promise<OrionSiteSummary> {
	const data = await apiFetch<SiteSummaryData>('/orion/v1/site/summary', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
		},
		body: JSON.stringify({ message }),
	});

	return data.summary;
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
