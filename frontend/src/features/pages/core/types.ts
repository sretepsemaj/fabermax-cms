export type CmsPage = {
	id: number;
	title: string;
	path: string;
	template: string;
	published: boolean;
	show_in_nav: boolean;
	nav_label?: string | null;
	nav_order?: number | null;
	seo_title?: string | null;
	seo_description?: string | null;
	content?: Record<string, unknown> | unknown[] | null;
	created_at: string;
	updated_at: string;
};

export type CmsPageTemplateMetadata = {
	value: string;
	label: string;
	description: string;
	// JSON Schema of the template's content, from the backend's Pydantic models.
	content_schema: Record<string, unknown>;
};
