export type CmsPage = {
	id: number;
	title: string;
	path: string;
	template: string;
	published: boolean;
	showInNav: boolean;
	navLabel?: string | null;
	navOrder?: number | null;
	seoTitle?: string | null;
	seoDescription?: string | null;
	content?: Record<string, unknown> | unknown[] | null;
	createdAt: string;
	updatedAt: string;
};

export type CmsTemplateFieldOption = {
	value: string;
	label: string;
	ui?: string;
};

export type CmsTemplateField = {
	name: string;
	label: string;
	input: 'text' | 'textarea' | 'email' | 'select';
	description?: string;
	default?: string;
	placeholder?: string;
	rows?: number;
	options?: CmsTemplateFieldOption[];
	ui?: string;
};

export type CmsPageTemplateMetadata = {
	value: string;
	label: string;
	description: string;
	structured_fields: CmsTemplateField[];
};

export type AdminImage = {
	id: number | string;
	title?: string;
	webp?: string;
	thumb?: string;
};

export type AdminContentMediaListItem = {
	id: number;
	file_key: string;
	title: string;
	description: string;
	webp_path: string;
	thumb_path: string;
	created_at?: string;
};

export type AdminContentMediaUploadResponse = {
	id: number;
	file_key: string;
	title: string;
	description: string;
	webp_path: string;
	thumb_path: string;
};