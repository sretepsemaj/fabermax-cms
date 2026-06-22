type Translate = (key: string, fallback: string) => string;

export type OrionSiteProfileLabels = {
	shortReply: string;
	heldReply: string;
	confirmSummary: string;
	editSummary: string;
	confirmedReply: string;
	editReply: string;
	siteProfileEditSiteType: string;
	siteProfileEditStarterPages: string;
	siteProfileContinueToSiteConfig: string;
	proposalError: string;
	applyProposal: string;
	applySuccess: string;
	applyError: string;
};

const labelDefinitions: Record<keyof OrionSiteProfileLabels, readonly [string, string]> = {
	shortReply: ['admin.orion.assistant.short_reply', 'I have this note. For the next step, add a little more context: the site name, what kind of work this is, who it is for, and the feeling you want.'],
	heldReply: ['admin.orion.assistant.held_reply', 'Got it. I am holding that as context for {title}.\n\nNext Orion step: turn this message into structured fields, show you a plain-language summary, and ask before anything is saved.'],
	confirmSummary: ['admin.orion.assistant.confirm_summary', 'Continue'],
	editSummary: ['admin.orion.assistant.edit_summary', 'Change something'],
	confirmedReply: ['admin.orion.assistant.confirmed_reply', 'Great. I will treat this as confirmed context. The next step will be preparing a site profile proposal, and I will ask before saving anything.'],
	editReply: ['admin.orion.assistant.edit_reply', 'No problem. Tell me what to change or add.'],
	siteProfileEditSiteType: ['admin.orion.assistant.site_profile_edit_site_type', 'Edit Site Type'],
	siteProfileEditStarterPages: ['admin.orion.assistant.site_profile_edit_starter_pages', 'Edit Starter Pages'],
	siteProfileContinueToSiteConfig: ['admin.orion.assistant.site_profile_continue_to_site_config', 'Continue to Site Identity & Theme'],
	proposalError: ['admin.orion.assistant.proposal_error', 'Orion could not prepare the site profile proposal yet. Check the Orion API route and try again.'],
	applyProposal: ['admin.orion.assistant.apply_proposal', 'Apply site profile'],
	applySuccess: ['admin.orion.assistant.apply_success', 'Site profile applied. Next, we can continue with Site Identity & Theme.'],
	applyError: ['admin.orion.assistant.apply_error', 'Orion could not save the site profile yet. Check the Orion API route and try again.'],
};

export function buildSiteProfileAssistantLabels(t: Translate): OrionSiteProfileLabels {
	return Object.fromEntries(
		Object.entries(labelDefinitions).map(([name, [key, fallback]]) => [name, t(key, fallback)]),
	) as OrionSiteProfileLabels;
}

export const fallbackSiteProfileLabels = buildSiteProfileAssistantLabels((_key, fallback) => fallback);
