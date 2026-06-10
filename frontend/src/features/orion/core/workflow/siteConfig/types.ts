export type OrionSiteSummary = {
	admin_message?: string;
	model_status?: string;
	model_input?: Record<string, unknown>;
	site_name: string;
	short_description: string;
	logo_preference: string;
	logo_path: string;
	site_name_font: string;
	style_words: string[];
	color_preferences: string[];
	font_preference: string;
	primary_font: string;
	primary_color: string;
	accent_color: string;
	theme_mode: 'light' | 'dark' | '' | string;
	corner_style: 'square' | 'soft' | 'rounded' | string;
	container_width: string;
	content_width: string;
	card_radius: string;
	button_radius: string;
	input_radius: string;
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
	apply_mode: 'put' | 'patch';
	metadata: Record<string, unknown>;
};

export type OrionSitePostProposalResult = {
	summary: OrionSiteSummary;
	proposal: OrionSiteProposal;
};

export type OrionSitePatchChange = {
	field:
		| 'site_name'
		| 'short_description'
		| 'logo_preference'
		| 'style_words'
		| 'color_preferences'
		| 'font_preference'
		| 'corner_style'
		| 'seo_title'
		| 'seo_description'
		| string;
	label: string;
	current_value: string | string[] | null;
	suggested_value: string | string[] | null;
	reason: string;
};

export type OrionSitePatchProposal = {
	changes: OrionSitePatchChange[];
	agent_notes: string;
	metadata: Record<string, unknown>;
};

export type OrionSiteDecision = {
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
