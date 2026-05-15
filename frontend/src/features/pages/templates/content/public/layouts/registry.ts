import ContentCenter from './ContentCenter.astro';
import ContentLeft from './ContentLeft.astro';
import ContentRight from './ContentRight.astro';

import type { ContentSectionLayout } from '../../schema/types';

type ContentLayoutComponent = (typeof ContentCenter) | (typeof ContentLeft) | (typeof ContentRight);

export const contentSectionLayoutRegistry = {
	centered: ContentCenter,
	'image-left': ContentLeft,
	'image-right': ContentRight,
} satisfies Record<ContentSectionLayout, ContentLayoutComponent>;
