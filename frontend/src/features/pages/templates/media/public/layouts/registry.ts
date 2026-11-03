import ImageDrawerGrid from './ImageDrawerGrid.astro';
import ImageFlow from './ImageFlow.astro';
import ImageGrid from './ImageGrid.astro';

import type { ImageGalleryLayout } from '../../schema/types';

export const imageGalleryLayoutRegistry = {
	grid: ImageGrid,
	drawer: ImageDrawerGrid,
	flow: ImageFlow,
} satisfies Record<ImageGalleryLayout, typeof ImageGrid>;
