import type { OrionLabels } from '../../core/types';

type Translate = (key: string, fallback: string) => string;

type OrionAssistantUiLabels = {
	launcher: string;
	assistantTitle: string;
	answerLabel: string;
	placeholder: string;
	clear: string;
	continue: string;
	goBack: string;
	collapseLabel: string;
	expandLabel: string;
	closeLabel: string;
};

export type OrionAssistantLabelPayload = OrionLabels & OrionAssistantUiLabels;

const labelDefinitions: Record<keyof OrionAssistantLabelPayload, readonly [string, string]> = {
	launcher: ['admin.orion.assistant.launcher', 'Orion'],
	assistantTitle: ['admin.orion.assistant.title', 'Orion Assistant'],
	answerLabel: ['admin.orion.assistant.answer_label', 'Your answer'],
	placeholder: ['admin.orion.assistant.placeholder', 'Type naturally. Orion will ask for anything missing.'],
	clear: ['admin.orion.assistant.clear', 'Clear'],
	continue: ['admin.orion.assistant.continue', 'Continue'],
	goBack: ['admin.orion.assistant.go_back', 'Go back'],
	collapseLabel: ['admin.orion.assistant.collapse_label', 'Collapse assistant'],
	expandLabel: ['admin.orion.assistant.expand_label', 'Expand assistant'],
	closeLabel: ['admin.orion.assistant.close_label', 'Close assistant'],
	shortReply: ['admin.orion.assistant.short_reply', 'I have this note. For the next step, add a little more context: the site name, what kind of work this is, who it is for, and the feeling you want.'],
	heldReply: ['admin.orion.assistant.held_reply', 'Got it. I am holding that as context for {title}.\n\nNext Orion step: turn this message into structured fields, show you a plain-language summary, and ask before anything is saved.'],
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
	confirmSummary: ['admin.orion.assistant.confirm_summary', 'Continue'],
	editSummary: ['admin.orion.assistant.edit_summary', 'Change something'],
	confirmedReply: ['admin.orion.assistant.confirmed_reply', 'Great. I will treat this as confirmed context. The next step will be preparing a site profile proposal, and I will ask before saving anything.'],
	editReply: ['admin.orion.assistant.edit_reply', 'No problem. Tell me what to change or add.'],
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
	siteProfileEditSiteType: ['admin.orion.assistant.site_profile_edit_site_type', 'Edit Site Type'],
	siteProfileEditStarterPages: ['admin.orion.assistant.site_profile_edit_starter_pages', 'Edit Starter Pages'],
	siteProfileContinueToSiteConfig: ['admin.orion.assistant.site_profile_continue_to_site_config', 'Continue to Site Identity & Theme'],
	proposalError: ['admin.orion.assistant.proposal_error', 'Orion could not prepare the site profile proposal yet. Check the Orion API route and try again.'],
	applyProposal: ['admin.orion.assistant.apply_proposal', 'Apply site profile'],
	applySuccess: ['admin.orion.assistant.apply_success', 'Site profile applied. Next, we can continue with Site Identity & Theme.'],
	applyError: ['admin.orion.assistant.apply_error', 'Orion could not save the site profile yet. Check the Orion API route and try again.'],
	siteConfigStep: ['admin.orion.site_config.step', 'Step 02'],
	siteConfigTitle: ['admin.orion.site_config.title', 'Site Identity & Theme'],
	siteConfigGoal: ['admin.orion.site_config.goal', 'Start with the site name, optional logo, and shared typography defaults.'],
	siteConfigPrompt: ['admin.orion.site_config.prompt', 'This page controls your site name, logo, typography, and color theme for the entire site.\n\nFor the first section, give me:\n1. Your site name\n2. Whether you already have a logo file path\n3. Optional logo alt text if you already know it\n\nTypography, colors, and shared theme defaults come in the next sections.'],
	siteConfigTransition: ['admin.orion.assistant.site_config_transition', 'Great. Site Profile is saved. Now let’s prepare your branding and site theme, starting with the basic brand identity.'],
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
	siteConfirmedReply: ['admin.orion.assistant.site_confirmed_reply', 'Great. I will prepare a Site Identity & Theme proposal and ask before saving anything.'],
	siteProposalIntro: ['admin.orion.assistant.site_proposal_intro', 'Ready to save Site Identity & Theme'],
	siteProposalName: ['admin.orion.assistant.site_proposal_name', 'Site name'],
	siteProposalFont: ['admin.orion.assistant.site_proposal_font', 'Font'],
	siteProposalTheme: ['admin.orion.assistant.site_proposal_theme', 'Theme'],
	siteProposalSeoTitle: ['admin.orion.assistant.site_proposal_seo_title', 'SEO title'],
	siteProposalSeoDescription: ['admin.orion.assistant.site_proposal_seo_description', 'SEO description'],
	siteProposalNotes: ['admin.orion.assistant.site_proposal_notes', 'Agent notes'],
	siteProposalError: ['admin.orion.assistant.site_proposal_error', 'Orion could not prepare the Site Identity & Theme proposal yet. Check the Orion API route and try again.'],
	siteApplyProposal: ['admin.orion.assistant.site_apply_proposal', 'Apply identity & theme'],
	siteApplySuccess: ['admin.orion.assistant.site_apply_success', 'Site Identity & Theme saved. Let’s move to Header & Navigation in Step 03.'],
	siteApplyError: ['admin.orion.assistant.site_apply_error', 'Orion could not save Site Identity & Theme yet. Check the Orion API route and try again.'],
	siteConfigContinueToHeaderNav: ['admin.orion.assistant.site_config_continue_to_header_nav', 'Continue to Header & Navigation'],
	pagesStep: ['admin.orion.pages.step', 'Step 04'],
	pagesTitle: ['admin.orion.pages.title', 'Pages'],
	pagesGoal: ['admin.orion.pages.goal', 'Help plan and edit pages using the existing CMS page templates.'],
	pagesPrompt: ['admin.orion.pages.prompt', 'Tell me what this page or section should communicate. I can help turn that into page content using the existing templates.'],
	contactContextIntro: ['admin.orion.assistant.contact_context_intro', 'For contact pages, Orion can use intro, contact details, and form blocks. Tell me what should appear on this page.'],
	contactSummaryIntro: ['admin.orion.assistant.contact_summary_intro', 'Here is the contact page flow Orion prepared:'],
	contactSummaryBlocks: ['admin.orion.assistant.contact_summary_blocks', 'Available blocks'],
	contactSummaryLayouts: ['admin.orion.assistant.contact_summary_layouts', 'Layouts'],
	contactSummaryModelStatus: ['admin.orion.assistant.contact_summary_model_status', 'Model status'],
	contactConfirmedReply: ['admin.orion.assistant.contact_confirmed_reply', 'Great. I will prepare a contact page proposal and ask before saving anything.'],
	contactProposalIntro: ['admin.orion.assistant.contact_proposal_intro', 'Here is the contact page setup I would prepare:'],
	contactProposalHeader: ['admin.orion.assistant.contact_proposal_header', 'Page heading'],
	contactProposalSections: ['admin.orion.assistant.contact_proposal_sections', 'Sections'],
	contactProposalNotes: ['admin.orion.assistant.contact_proposal_notes', 'Agent notes'],
	contactProposalError: ['admin.orion.assistant.contact_proposal_error', 'Orion could not prepare the contact page proposal yet. Check the Orion API route and try again.'],
	contactApplyProposal: ['admin.orion.assistant.contact_apply_proposal', 'Save contact page'],
	contactApplySuccess: ['admin.orion.assistant.contact_apply_success', 'Contact page saved.'],
	contactApplyError: ['admin.orion.assistant.contact_apply_error', 'Orion could not save the contact page yet. Check the Orion API route and try again.'],
};

export function buildOrionAssistantLabels(t: Translate): OrionAssistantLabelPayload {
	return Object.fromEntries(
		Object.entries(labelDefinitions).map(([name, [key, fallback]]) => [name, t(key, fallback)]),
	) as OrionAssistantLabelPayload;
}

export const fallbackLabels = buildOrionAssistantLabels((_key, fallback) => fallback);
