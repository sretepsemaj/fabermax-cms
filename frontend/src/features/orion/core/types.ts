import type { OrionSiteProfileProposal, OrionSummary } from './workflow/siteProfile/types';
import type { OrionContactProposal, OrionContactSummary } from './workflow/contactPage/types';
import type { OrionSitePatchProposal, OrionSiteProposal, OrionSiteSummary } from './workflow/siteConfig/types';

export type {
	OrionAdminHomeDecision,
	OrionAdminHomeDecisionMode,
} from './workflow/adminHome/types';
export type {
	OrionContactBlockCapability,
	OrionContactContext,
	OrionContactProposal,
	OrionContactSummary,
} from './workflow/contactPage/types';
export type {
	OrionDefaultPageDefinition,
	OrionSetupQuestion,
	OrionSiteProfileProposal,
	OrionSummary,
} from './workflow/siteProfile/types';
export type {
	OrionSiteDecision,
	OrionSitePatchProposal,
	OrionSiteProposal,
	OrionSiteSummary,
} from './workflow/siteConfig/types';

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
	id:
		| 'start_step_01'
		| 'route_to_step'
		| 'confirm_summary'
		| 'edit_summary'
		| 'apply_proposal'
		| 'switch_to_branding'
		| 'switch_to_typography'
		| 'switch_to_theme'
		| 'switch_to_components'
		| 'switch_to_seo';
	label: string;
	href?: string;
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

export type OrionWorkflowDomain = 'admin_home' | 'site_profile' | 'site' | 'contact_page';

export type OrionWorkflowStep = 'collecting' | 'summary_ready' | 'confirmed' | 'proposal_ready' | 'applied';

export type OrionWorkflowState = {
	domain: OrionWorkflowDomain;
	step: OrionWorkflowStep;
	activeCardKey?: string | null;
	summary: OrionWorkflowSummary | null;
	proposal: OrionWorkflowProposal | null;
};

export type OrionWorkflowSummary = OrionSummary | OrionSiteSummary | OrionContactSummary;

export type OrionWorkflowProposal =
	| OrionSiteProfileProposal
	| OrionSiteProposal
	| OrionSitePatchProposal
	| OrionContactProposal;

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
	summaryMediaRoles: string;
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
	proposalMediaRoles: string;
	proposalCollections: string;
	proposalTemplates: string;
	proposalPages: string;
	proposalNotes: string;
	proposalError: string;
	applyProposal: string;
	applySuccess: string;
	applyError: string;
	siteConfigStep: string;
	siteConfigTitle: string;
	siteConfigGoal: string;
	siteConfigPrompt: string;
	siteConfigTransition: string;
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
	contactContextIntro: string;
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
