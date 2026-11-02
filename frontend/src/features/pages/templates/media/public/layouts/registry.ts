import ImageDrawerGrid from './ImageDrawerGrid.astro';
import ImageGrid from './ImageGrid.astro';

import type { ImageGalleryLayout } from '../../schema/types';

export const imageGalleryLayoutRegistry = {
	grid: ImageGrid,
	drawer: ImageDrawerGrid,
} satisfies Record<ImageGalleryLayout, typeof ImageGrid>;
