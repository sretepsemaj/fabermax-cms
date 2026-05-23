export type PageBlockAction = {
	label: string;
	href: string;
	style?: 'primary' | 'secondary';
};

export type PageBlockSection = {
	type: 'hero' | 'text';
	variant?: string;
	content: Record<string, string>;
	actions?: PageBlockAction[];
};

export type PageBlockPlan = {
	schema: 'page.blocks.v1';
	title: string;
	sections: PageBlockSection[];
};
