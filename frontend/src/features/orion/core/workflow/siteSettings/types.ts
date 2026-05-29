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
