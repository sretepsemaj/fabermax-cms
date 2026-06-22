type Translate = (key: string, fallback: string) => string;

export type OrionSiteConfigLabels = {
	editSummary: string;
	editReply: string;
	siteConfigStep: string;
	siteConfigTitle: string;
	siteConfigGoal: string;
	siteConfigPrompt: string;
	siteConfigTransition: string;
	siteConfirmedReply: string;
	siteProposalError: string;
	siteApplyProposal: string;
	siteApplySuccess: string;
	siteApplyError: string;
	siteConfigContinueToHeaderNav: string;
};

const labelDefinitions: Record<keyof OrionSiteConfigLabels, readonly [string, string]> = {
	editSummary: ['admin.orion.assistant.edit_summary', 'Change something'],
	editReply: ['admin.orion.assistant.edit_reply', 'No problem. Tell me what to change or add.'],
	siteConfigStep: ['admin.orion.site_config.step', 'Step 02'],
	siteConfigTitle: ['admin.orion.site_config.title', 'Site Identity & Theme'],
	siteConfigGoal: ['admin.orion.site_config.goal', 'Start with the site name, optional logo, and shared typography defaults.'],
	siteConfigPrompt: ['admin.orion.site_config.prompt', 'This page sets your site name, logo, typography, theme, and default SEO.\n\nFor Branding, tell me your site name and any logo details you already have.'],
	siteConfigTransition: ['admin.orion.assistant.site_config_transition', 'Great. Site Profile is saved. Now let’s prepare your branding and site theme, starting with the basic brand identity.'],
	siteConfirmedReply: ['admin.orion.assistant.site_confirmed_reply', 'Great. I will prepare a Site Identity & Theme proposal and ask before saving anything.'],
	siteProposalError: ['admin.orion.assistant.site_proposal_error', 'Orion could not prepare the Site Identity & Theme proposal yet. Check the Orion API route and try again.'],
	siteApplyProposal: ['admin.orion.assistant.site_apply_proposal', 'Apply identity & theme'],
	siteApplySuccess: ['admin.orion.assistant.site_apply_success', 'Site Identity & Theme saved. Let’s move to Header & Navigation in Step 03.'],
	siteApplyError: ['admin.orion.assistant.site_apply_error', 'Orion could not save Site Identity & Theme yet. Check the Orion API route and try again.'],
	siteConfigContinueToHeaderNav: ['admin.orion.assistant.site_config_continue_to_header_nav', 'Continue to Header & Navigation'],
};

export function buildSiteConfigAssistantLabels(t: Translate): OrionSiteConfigLabels {
	return Object.fromEntries(
		Object.entries(labelDefinitions).map(([name, [key, fallback]]) => [name, t(key, fallback)]),
	) as OrionSiteConfigLabels;
}

export const fallbackSiteConfigLabels = buildSiteConfigAssistantLabels((_key, fallback) => fallback);
