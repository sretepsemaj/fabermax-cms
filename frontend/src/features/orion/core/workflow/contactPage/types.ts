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
