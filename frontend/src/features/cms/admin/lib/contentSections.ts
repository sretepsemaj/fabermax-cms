export type ContentSection = {
	layout_variant: string;
	heading: string;
	body: string;
	image_path: string;
};

export const DEFAULT_CONTENT_SECTION: ContentSection = {
	layout_variant: 'centered',
	heading: '',
	body: '',
	image_path: '',
};

export function normalizeContentSections(raw: unknown): ContentSection[] {
	if (!Array.isArray(raw)) return [DEFAULT_CONTENT_SECTION];

	const mapped = raw
		.map((section: any) => {
			const layoutVariant = typeof section?.layout_variant === 'string' ? section.layout_variant : 'centered';
			return {
				layout_variant: layoutVariant || 'centered',
				heading: typeof section?.heading === 'string' ? section.heading : '',
				body: typeof section?.body === 'string' ? section.body : '',
				image_path: typeof section?.image_path === 'string' ? section.image_path : '',
			};
		})
		.filter(
			(section: ContentSection) =>
				typeof section.layout_variant === 'string' &&
				typeof section.heading === 'string' &&
				typeof section.body === 'string' &&
				typeof section.image_path === 'string',
		);

	return mapped.length > 0 ? mapped : [DEFAULT_CONTENT_SECTION];
}
