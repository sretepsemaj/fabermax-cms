export type CmsTemplatePreview =
	| 'content'
	| 'contact'
	| 'about'
	| 'story'
	| 'images'
	| 'custom';

export type CmsTemplatePreviewDefinition = {
	value: string;
	preview: CmsTemplatePreview;
};

export type CmsTemplateCardDefinition = {
	value: string;
	label: string;
	description?: string;
	preview: CmsTemplatePreview;
};

export const CMS_TEMPLATE_PREVIEWS: CmsTemplatePreviewDefinition[] = [
	{ value: 'content', preview: 'content' },
	{ value: 'contact', preview: 'contact' },
	{ value: 'about', preview: 'about' },
	{ value: 'story', preview: 'story' },
	{ value: 'images', preview: 'images' },
];

export function getCmsTemplatePreview(
	value: string | null | undefined,
): CmsTemplatePreview {
	const normalized = String(value || '').trim().toLowerCase();
	return (
		CMS_TEMPLATE_PREVIEWS.find((template) => template.value === normalized)?.preview ||
		'custom'
	);
}