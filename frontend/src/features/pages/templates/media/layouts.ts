import type { ImageGalleryLayout } from './schema/types';

export const IMAGE_GALLERY_LAYOUT_VALUES = ['grid', 'drawer', 'flow', 'scenes'] as const satisfies readonly ImageGalleryLayout[];

export const IMAGE_GALLERY_LAYOUT_OPTIONS: { value: ImageGalleryLayout; label: string; description: string }[] = [
	{ value: 'grid', label: 'Grid', description: 'Even image cards in a responsive gallery grid.' },
	{ value: 'drawer', label: 'Drawer', description: 'Photos only; the name and details slide out of the photo you point at.' },
	{ value: 'flow', label: 'Flow', description: 'Each piece fills the screen in turn as people scroll, fading into the next; names appear when pointed at.' },
	{ value: 'scenes', label: 'Scenes', description: 'Each piece holds the screen in turn as people scroll, its name, category and medium beside it (under it on a phone); the picture first, then its words.' },
];

export function isImageGalleryLayout(value: unknown): value is ImageGalleryLayout {
	return typeof value === 'string' && IMAGE_GALLERY_LAYOUT_VALUES.includes(value as ImageGalleryLayout);
}

export function resolveImageGalleryLayout(value: unknown): ImageGalleryLayout {
	return isImageGalleryLayout(value) ? value : 'grid';
}
