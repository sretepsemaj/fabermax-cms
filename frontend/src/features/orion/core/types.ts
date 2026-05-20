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
	actions?: OrionMessageAction[];
};

export type OrionMessageAction = {
	id: 'confirm_summary' | 'edit_summary';
	label: string;
};

export type OrionWorkflowStep = 'collecting' | 'summary_ready' | 'confirmed';

export type OrionSummary = {
	site_type: string;
	work: string;
	audience: string;
	tone: string;
	missing_fields: string[];
};

export type OrionWorkflowState = {
	step: OrionWorkflowStep;
	summary: OrionSummary | null;
};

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
	summarySiteType: string;
	summaryWork: string;
	summaryAudience: string;
	summaryTone: string;
	summaryMissing: string;
	summaryEmpty: string;
	confirmSummary: string;
	editSummary: string;
	confirmedReply: string;
	editReply: string;
};
