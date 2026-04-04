import type { ContentSection } from '../types';
import { CONTENT_LAYOUT_VALUES } from '../layouts';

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
			const rawLayout = section?.layout_variant;

			const layoutVariant =
				typeof rawLayout === 'string' && CONTENT_LAYOUT_VALUES.includes(rawLayout as any)
					? rawLayout
					: 'centered';

			return {
				layout_variant: layoutVariant,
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