export const CONTENT_LAYOUT_VALUES = ['centered', 'image-left', 'image-right'] as const;

export type sectionLayout = (typeof CONTENT_LAYOUT_VALUES)[number];

export const CONTENT_SECTION_LAYOUT_OPTIONS: { value: sectionLayout; label: string }[] = [
	{ value: 'centered', label: 'Centered' },
	{ value: 'image-left', label: 'Image Left' },
	{ value: 'image-right', label: 'Image Right' },
];

export function issectionLayout(value: unknown): value is sectionLayout {
	return typeof value === 'string' && CONTENT_LAYOUT_VALUES.includes(value as sectionLayout);
}

export function resolveSectionLayout(value: unknown): sectionLayout {
	return issectionLayout(value) ? value : 'centered';
}