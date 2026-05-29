import { apiFetch } from '../../../lib/api';
import type {
	OrionContactCapabilities,
	OrionContactProposal,
	OrionContactSummary,
	OrionSiteDecision,
	OrionSiteProposal,
	OrionSiteSummary,
} from '../core/types';
import type {
	OrionSiteProfileDecision,
	OrionSiteProfileProposal,
	OrionSummary,
} from '../core/workflow/siteProfile';
import type { SiteProfile } from '../../siteProfile/core/types';
import type { SiteSettings } from '../../site/core/types';
import type { CmsPage } from '../../pages/core/types';

type SiteProfileSummaryData = {
	summary: OrionSummary;
};

type SiteProfileProposalData = {
	proposal: OrionSiteProfileProposal;
};

type SiteProfileDecisionData = {
	decision: OrionSiteProfileDecision;
};

type SiteSummaryData = {
	summary: OrionSiteSummary;
};

type SiteDecisionData = {
	decision: OrionSiteDecision;
};

type SiteProposalData = {
	proposal: OrionSiteProposal;
};

type ContactCapabilitiesData = {
	capabilities: OrionContactCapabilities;
};

type ContactSummaryData = {
	summary: OrionContactSummary;
};

type ContactProposalData = {
	proposal: OrionContactProposal;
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

export async function getContactPageCapabilities(): Promise<OrionContactCapabilities> {
	const data = await apiFetch<ContactCapabilitiesData>('/orion/v1/pages/contact/capabilities');
	return data.capabilities;
}

export async function summarizeContactPageContext(
	message: string,
	options: { pageId: number | null; currentContent?: Record<string, unknown> | null },
): Promise<OrionContactSummary> {
	const data = await apiFetch<ContactSummaryData>('/orion/v1/pages/contact/summary', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
		},
		body: JSON.stringify({
			message,
			page_id: options.pageId,
			current_content: options.currentContent ?? null,
		}),
	});

	return data.summary;
}

export async function proposeContactPage(summary: OrionContactSummary): Promise<OrionContactProposal> {
	const data = await apiFetch<ContactProposalData>('/orion/v1/pages/contact/proposal', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
		},
		body: JSON.stringify({ summary }),
	});

	return data.proposal;
}

export async function applyContactPageProposal(
	pageId: number,
	proposal: OrionContactProposal,
): Promise<CmsPage> {
	const data = await apiFetch<{ page?: CmsPage }>('/orion/v1/pages/contact/apply', {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
		},
		body: JSON.stringify({ page_id: pageId, proposal }),
	});

	return data.page as CmsPage;
}
