import type { ContentSectionLayout } from './schema/types';

export const CONTENT_LAYOUT_VALUES = ['centered', 'image-left', 'image-right'] as const satisfies readonly ContentSectionLayout[];

export const CONTENT_SECTION_LAYOUT_OPTIONS: { value: ContentSectionLayout; label: string }[] = [
	{ value: 'centered', label: 'Centered' },
	{ value: 'image-left', label: 'Image Left' },
	{ value: 'image-right', label: 'Image Right' },
];

export function issectionLayout(value: unknown): value is ContentSectionLayout {
	return typeof value === 'string' && CONTENT_LAYOUT_VALUES.includes(value as ContentSectionLayout);
}

export function resolveSectionLayout(value: unknown): ContentSectionLayout {
	return issectionLayout(value) ? value : 'centered';
}
