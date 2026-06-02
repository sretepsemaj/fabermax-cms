import { apiFetch } from '../../../../lib/api';
import { patchAdminSiteConfig } from '../../../siteConfig/admin/api';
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

export async function applySiteProposal(proposal: OrionSiteProposal): Promise<unknown> {
	return await apiFetch<unknown>('/orion/v1/site/apply', {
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

export async function applySitePatch(patch: OrionSitePatchProposal): Promise<SiteConfig> {
	const payload = patch.metadata.site_settings_patch;
	return await patchAdminSiteConfig(
		payload && typeof payload === 'object' && !Array.isArray(payload)
			? legacySitePatchToSiteConfigPatch(payload as Record<string, unknown>)
			: {},
	);
}

function legacySitePatchToSiteConfigPatch(payload: Record<string, unknown>): Partial<SiteConfig> {
	const patch: Partial<SiteConfig> = {};

	if ('site_name' in payload || 'logo_path' in payload) {
		patch.identity = {
			site_name: typeof payload.site_name === 'string' ? payload.site_name : 'My Site',
			logo_path: typeof payload.logo_path === 'string' ? payload.logo_path : null,
		};
	}

	if ('site_name_font' in payload) {
		patch.brand = {
			site_name_font: typeof payload.site_name_font === 'string' ? payload.site_name_font : null,
		};
	}

	if ('primary_font' in payload || 'theme' in payload) {
		const theme = payload.theme && typeof payload.theme === 'object' && !Array.isArray(payload.theme)
			? payload.theme as Record<string, unknown>
			: {};
		patch.theme = {
			...theme,
			primary_font: typeof payload.primary_font === 'string' ? payload.primary_font : null,
		};
	}

	if ('default_seo_title' in payload || 'default_seo_description' in payload) {
		patch.seo_defaults = {
			title: typeof payload.default_seo_title === 'string' ? payload.default_seo_title : null,
			description: typeof payload.default_seo_description === 'string' ? payload.default_seo_description : null,
		};
	}

	return patch;
}
