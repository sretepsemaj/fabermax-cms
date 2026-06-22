type Translate = (key: string, fallback: string) => string;

export type OrionSiteProfileWorkflowLabels = {
	summaryIntro: string;
	summarySiteType: string;
	summaryBusinessType: string;
	summaryWork: string;
	summaryAudience: string;
	summaryTemplates: string;
	summaryDefaultPages: string;
	summaryDeferred: string;
	summaryMissing: string;
	summaryEmpty: string;
	summaryError: string;
	proposalIntro: string;
	proposalProfileKey: string;
	proposalDescription: string;
	proposalTemplates: string;
	proposalPages: string;
	proposalNotes: string;
	siteProfileSetupSection: string;
	siteProfilePagesSection: string;
	siteProfileNavigationPages: string;
};

const labelDefinitions: Record<keyof OrionSiteProfileWorkflowLabels, readonly [string, string]> = {
	summaryIntro: ['admin.orion.assistant.summary_intro', 'Here is what I understood:'],
	summarySiteType: ['admin.orion.assistant.summary_site_type', 'Site type'],
	summaryBusinessType: ['admin.orion.assistant.summary_business_type', 'Business type'],
	summaryWork: ['admin.orion.assistant.summary_work', 'Work'],
	summaryAudience: ['admin.orion.assistant.summary_audience', 'Audience'],
	summaryTemplates: ['admin.orion.assistant.summary_templates', 'Templates'],
	summaryDefaultPages: ['admin.orion.assistant.summary_default_pages', 'Starter pages'],
	summaryDeferred: ['admin.orion.assistant.summary_deferred', 'Later in Site Identity & Theme'],
	summaryMissing: ['admin.orion.assistant.summary_missing', 'Still missing'],
	summaryEmpty: ['admin.orion.assistant.summary_empty', 'Not sure yet'],
	summaryError: ['admin.orion.assistant.summary_error', 'Orion could not summarize that yet. Check the Orion API route and try again.'],
	proposalIntro: ['admin.orion.assistant.proposal_intro', 'Ready to apply this Site Profile'],
	proposalProfileKey: ['admin.orion.assistant.proposal_profile_key', 'Profile key'],
	proposalDescription: ['admin.orion.assistant.proposal_description', 'Description'],
	proposalTemplates: ['admin.orion.assistant.proposal_templates', 'Templates'],
	proposalPages: ['admin.orion.assistant.proposal_pages', 'Starter pages'],
	proposalNotes: ['admin.orion.assistant.proposal_notes', 'Agent notes'],
	siteProfileSetupSection: ['admin.orion.assistant.site_profile_setup_section', 'Site Setup'],
	siteProfilePagesSection: ['admin.orion.assistant.site_profile_pages_section', 'Pages'],
	siteProfileNavigationPages: ['admin.orion.assistant.site_profile_navigation_pages', 'Navigation pages'],
};

export function buildSiteProfileWorkflowLabels(t: Translate): OrionSiteProfileWorkflowLabels {
	return Object.fromEntries(
		Object.entries(labelDefinitions).map(([name, [key, fallback]]) => [name, t(key, fallback)]),
	) as OrionSiteProfileWorkflowLabels;
}

export const fallbackSiteProfileWorkflowLabels = buildSiteProfileWorkflowLabels((_key, fallback) => fallback);
