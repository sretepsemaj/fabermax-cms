type Translate = (key: string, fallback: string) => string;

export type OrionSiteConfigWorkflowLabels = {
	summaryError: string;
	summaryEmpty: string;
	siteSummaryIntro: string;
	siteSummaryName: string;
	siteSummaryDescription: string;
	siteSummaryLogo: string;
	siteSummaryStyle: string;
	siteSummaryColors: string;
	siteSummaryFont: string;
	siteSummarySeoTitle: string;
	siteSummarySeoDescription: string;
	siteSeoDescriptionHelp: string;
	siteProposalIntro: string;
	siteProposalName: string;
	siteProposalFont: string;
	siteProposalTheme: string;
	siteProposalSeoTitle: string;
	siteProposalSeoDescription: string;
	siteProposalNotes: string;
};

const labelDefinitions: Record<keyof OrionSiteConfigWorkflowLabels, readonly [string, string]> = {
	summaryError: ['admin.orion.assistant.summary_error', 'Orion could not summarize that yet. Check the Orion API route and try again.'],
	summaryEmpty: ['admin.orion.assistant.summary_empty', 'Not sure yet'],
	siteSummaryIntro: ['admin.orion.assistant.site_summary_intro', 'Here is what I understood for Site Identity & Theme:'],
	siteSummaryName: ['admin.orion.assistant.site_summary_name', 'Site name'],
	siteSummaryDescription: ['admin.orion.assistant.site_summary_description', 'Short description'],
	siteSummaryLogo: ['admin.orion.assistant.site_summary_logo', 'Logo'],
	siteSummaryStyle: ['admin.orion.assistant.site_summary_style', 'Style words'],
	siteSummaryColors: ['admin.orion.assistant.site_summary_colors', 'Colors'],
	siteSummaryFont: ['admin.orion.assistant.site_summary_font', 'Font'],
	siteSummarySeoTitle: ['admin.orion.assistant.site_summary_seo_title', 'SEO title'],
	siteSummarySeoDescription: ['admin.orion.assistant.site_summary_seo_description', 'SEO description'],
	siteSeoDescriptionHelp: ['admin.orion.assistant.site_seo_description_help', 'A search description is the short text Google or link previews may show under your site name. For this site, we can turn your words into a simple one-sentence description.'],
	siteProposalIntro: ['admin.orion.assistant.site_proposal_intro', 'Ready to save Site Identity & Theme'],
	siteProposalName: ['admin.orion.assistant.site_proposal_name', 'Site name'],
	siteProposalFont: ['admin.orion.assistant.site_proposal_font', 'Font'],
	siteProposalTheme: ['admin.orion.assistant.site_proposal_theme', 'Theme'],
	siteProposalSeoTitle: ['admin.orion.assistant.site_proposal_seo_title', 'SEO title'],
	siteProposalSeoDescription: ['admin.orion.assistant.site_proposal_seo_description', 'SEO description'],
	siteProposalNotes: ['admin.orion.assistant.site_proposal_notes', 'Agent notes'],
};

export function buildSiteConfigWorkflowLabels(t: Translate): OrionSiteConfigWorkflowLabels {
	return Object.fromEntries(
		Object.entries(labelDefinitions).map(([name, [key, fallback]]) => [name, t(key, fallback)]),
	) as OrionSiteConfigWorkflowLabels;
}

export const fallbackSiteConfigWorkflowLabels = buildSiteConfigWorkflowLabels((_key, fallback) => fallback);
