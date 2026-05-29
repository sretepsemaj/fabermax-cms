import type { OrionSiteProfileProposal, OrionSummary } from './workflow/siteProfile/types';

export type {
	OrionDefaultPageDefinition,
	OrionSetupQuestion,
	OrionSiteProfileProposal,
	OrionSummary,
} from './workflow/siteProfile/types';

export type OrionPageContext = {
	key: string;
	step: string;
	title: string;
	goal: string;
	prompt: string;
	allowedActions: string[];
};

export type OrionMessage = {
	role: 'assistant' | 'user';
	text: string;
	review?: OrionReviewCard;
	actions?: OrionMessageAction[];
};

export type OrionMessageAction = {
	id: 'confirm_summary' | 'edit_summary' | 'apply_proposal';
	label: string;
};

export type OrionReviewCard = {
	eyebrow?: string;
	title: string;
	description?: string;
	sections: OrionReviewSection[];
};

export type OrionReviewSection = {
	title: string;
	rows: OrionReviewRow[];
};

export type OrionReviewRow = {
	label: string;
	value: string | string[];
};

export type OrionWorkflowDomain = 'site_profile' | 'site' | 'contact_page';

export type OrionWorkflowStep = 'collecting' | 'summary_ready' | 'confirmed' | 'proposal_ready' | 'applied';

export type OrionWorkflowState = {
	domain: OrionWorkflowDomain;
	step: OrionWorkflowStep;
	summary: OrionWorkflowSummary | null;
	proposal: OrionWorkflowProposal | null;
};

export type OrionSiteSummary = {
	site_name: string;
	short_description: string;
	logo_preference: string;
	style_words: string[];
	color_preferences: string[];
	font_preference: string;
	seo_title: string;
	seo_description: string;
	missing_fields: string[];
};

export type OrionSiteProposal = {
	site_name: string;
	site_name_font: string | null;
	logo_path: string | null;
	primary_font: string | null;
	theme: Record<string, unknown> | null;
	default_seo_title: string | null;
	default_seo_description: string | null;
	agent_notes: string;
	metadata: Record<string, unknown>;
};

export type OrionSiteDecision = {
	mode: 'site_settings_update' | 'admin_help' | 'off_topic' | 'normal_chat';
	operation:
		| 'create_draft'
		| 'patch_draft'
		| 'answer_question'
		| 'redirect_to_step'
		| 'confirm_draft'
		| 'unknown';
	topic: string | null;
	answer: string | null;
	should_change_draft: boolean;
	confidence: 'low' | 'medium' | 'high';
	model_status: string;
	model_input: Record<string, unknown>;
};

export type OrionContactBlockCapability = {
	type: string;
	purpose: string;
	fields: string[];
	required_fields: string[];
};

export type OrionContactCapabilities = {
	template: 'contact';
	allowed_blocks: OrionContactBlockCapability[];
	layout_variants: string[];
	required_blocks: string[];
	max_sections: number;
	model_instruction: string;
};

export type OrionContactSummary = {
	template: 'contact';
	admin_message: string;
	page_id: number | null;
	capabilities: OrionContactCapabilities;
	model_status: string;
	model_input: Record<string, unknown>;
	missing_fields: string[];
};

export type OrionContactProposal = {
	template: 'contact';
	content: Record<string, unknown>;
	agent_notes: string;
	metadata: Record<string, unknown>;
};

export type OrionWorkflowSummary = OrionSummary | OrionSiteSummary | OrionContactSummary;

export type OrionWorkflowProposal = OrionSiteProfileProposal | OrionSiteProposal | OrionContactProposal;

export type OrionAssistantState = {
	enabled: boolean;
	open: boolean;
	expanded: boolean;
	position: { left: number; top: number } | null;
	messagesByPath: Record<string, OrionMessage[]>;
	workflowsByPath: Record<string, OrionWorkflowState>;
};

export type OrionLabels = {
	shortReply: string;
	heldReply: string;
	summaryIntro: string;
	summaryWebsiteSection: string;
	summaryStructureSection: string;
	summaryMediaSection: string;
	summaryLaterSection: string;
	summaryProfileKey: string;
	summarySiteType: string;
	summaryBusinessType: string;
	summaryWork: string;
	summaryAudience: string;
	summaryTone: string;
	summaryTemplates: string;
	summaryDefaultPages: string;
	summaryAssetRoles: string;
	summaryCollections: string;
	summaryDeferred: string;
	summaryMissing: string;
	summaryEmpty: string;
	confirmSummary: string;
	editSummary: string;
	confirmedReply: string;
	editReply: string;
	summaryError: string;
	proposalIntro: string;
	proposalProfileKey: string;
	proposalDescription: string;
	proposalAssetRoles: string;
	proposalCollections: string;
	proposalTemplates: string;
	proposalPages: string;
	proposalNotes: string;
	proposalError: string;
	applyProposal: string;
	applySuccess: string;
	applyError: string;
	siteSettingsStep: string;
	siteSettingsTitle: string;
	siteSettingsGoal: string;
	siteSettingsPrompt: string;
	siteSettingsTransition: string;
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
	siteConfirmedReply: string;
	siteProposalIntro: string;
	siteProposalName: string;
	siteProposalFont: string;
	siteProposalTheme: string;
	siteProposalSeoTitle: string;
	siteProposalSeoDescription: string;
	siteProposalNotes: string;
	siteProposalError: string;
	siteApplyProposal: string;
	siteApplySuccess: string;
	siteApplyError: string;
	pagesStep: string;
	pagesTitle: string;
	pagesGoal: string;
	pagesPrompt: string;
	contactCapabilitiesIntro: string;
	contactSummaryIntro: string;
	contactSummaryBlocks: string;
	contactSummaryLayouts: string;
	contactSummaryModelStatus: string;
	contactConfirmedReply: string;
	contactProposalIntro: string;
	contactProposalHeader: string;
	contactProposalSections: string;
	contactProposalNotes: string;
	contactProposalError: string;
	contactApplyProposal: string;
	contactApplySuccess: string;
	contactApplyError: string;
};
