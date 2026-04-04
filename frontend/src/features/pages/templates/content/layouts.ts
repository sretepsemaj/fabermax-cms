export const CONTENT_LAYOUT_VALUES = ['centered', 'image-left', 'image-right'] as const;

export type SectionLayout = (typeof CONTENT_LAYOUT_VALUES)[number];

export const CONTENT_SECTION_LAYOUT_OPTIONS: { value: SectionLayout; label: string }[] = [
	{ value: 'centered', label: 'Centered' },
	{ value: 'image-left', label: 'Image Left' },
	{ value: 'image-right', label: 'Image Right' },
];

export function issectionLayout(value: unknown): value is SectionLayout {
	return typeof value === 'string' && CONTENT_LAYOUT_VALUES.includes(value as SectionLayout);
}

export function resolveSectionLayout(value: unknown): SectionLayout {
	return issectionLayout(value) ? value : 'centered';
}