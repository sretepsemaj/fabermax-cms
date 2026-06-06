import type { OrionWorkflowState } from '../../types';

export type OrionSummary = {
	admin_message?: string;
	context?: Record<string, unknown> | null;
	model_status?: string;
	model_input?: Record<string, unknown>;
	suggested_profile_key: string;
	site_type: string;
	business_type: string;
	work: string;
	audience: string;
	tone: string[];
	suggested_templates: string[];
	suggested_default_pages: string[];
	suggested_media_roles: string[];
	suggested_collections: string[];
	deferred_to_site_config: string[];
	missing_fields: string[];
};

export type OrionDefaultPageDefinition = {
	title: string;
	path: string;
	template: string;
};

export type OrionSetupQuestion = {
	key: string;
	question: string;
	examples: string[];
};

export type OrionSiteProfileProposal = {
	profile_key: string;
	profile_version: string;
	label: string;
	description: string;
	status: string;
	is_active: boolean;
	media_vocabulary: {
		roles: string[];
		collections: string[];
	};
	enabled_templates: string[];
	default_pages: OrionDefaultPageDefinition[];
	setup_questions: OrionSetupQuestion[];
	agent_notes: string;
	metadata: Record<string, unknown>;
};

export type OrionSiteProfilePostProposalResult = {
	summary: OrionSummary;
	proposal: OrionSiteProfileProposal;
};

export type OrionSiteProfileDecision = {
	mode:
		| 'update_card'
		| 'answer_question'
		| 'save_card'
		| 'switch_card'
		| 'redirect_domain'
		| 'off_topic';
	card_key: string | null;
	target_card_key: string | null;
	target_domain_key: string | null;
	offer_navigation: boolean;
	topic: string | null;
	answer: string | null;
	reason: string | null;
	should_change_draft: boolean;
	confidence: 'low' | 'medium' | 'high';
	model_status: string;
	model_input: Record<string, unknown>;
};

export type SiteProfileRouteInput = {
	text: string;
	workflow: OrionWorkflowState;
};

export type SiteProfileRouteDecision =
	| { kind: 'confirm_summary' }
	| { kind: 'call_post_proposal' }
	| { kind: 'collect_correction' };
