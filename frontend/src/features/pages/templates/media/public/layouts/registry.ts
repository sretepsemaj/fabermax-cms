import ImageDrawerGrid from './ImageDrawerGrid.astro';
import ImageFlow from './ImageFlow.astro';
import ImageGrid from './ImageGrid.astro';
import ImageScenes from './ImageScenes.astro';

import type { ImageGalleryLayout } from '../../schema/types';

export const imageGalleryLayoutRegistry = {
	grid: ImageGrid,
	drawer: ImageDrawerGrid,
	flow: ImageFlow,
	scenes: ImageScenes,
} satisfies Record<ImageGalleryLayout, typeof ImageGrid>;
