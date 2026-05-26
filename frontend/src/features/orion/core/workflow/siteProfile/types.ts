import type { OrionWorkflowState } from '../../types';

export type OrionSummary = {
	suggested_profile_key: string;
	site_type: string;
	business_type: string;
	work: string;
	audience: string;
	tone: string[];
	suggested_templates: string[];
	suggested_default_pages: string[];
	suggested_asset_roles: string[];
	suggested_collections: string[];
	deferred_to_site_settings: string[];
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
	asset_vocabulary: {
		roles: string[];
		collections: string[];
	};
	enabled_templates: string[];
	default_pages: OrionDefaultPageDefinition[];
	setup_questions: OrionSetupQuestion[];
	agent_notes: string;
	metadata: Record<string, unknown>;
};

export type OrionSiteProfileIntent = {
	kind: 'confirm' | 'clarification_question' | 'correction' | 'new_setup_input' | 'off_topic';
	topic: string | null;
	answer: string | null;
	should_update_summary: boolean;
	confidence: 'low' | 'medium' | 'high';
	model_status: string;
	model_input: Record<string, unknown>;
};

export type OrionSiteProfileDecision = {
	mode: 'site_profile_update' | 'admin_help' | 'off_topic' | 'normal_chat';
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

export type SiteProfileRouteInput = {
	text: string;
	workflow: OrionWorkflowState;
};

export type SiteProfileRouteDecision =
	| { kind: 'confirm_summary' }
	| { kind: 'call_summary_model' }
	| { kind: 'collect_correction' };
